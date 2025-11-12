from sqlalchemy import select, and_, or_
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.error_handler import AppDatabaseError
from app.extensions.base_command import AsyncBaseCommand
from app.services.commodities.repositories.tenant_commodity_mapping_repository import TenantCommodityMappingRepository
from app.services.commodities.repositories.tenant_commodity_repository import TenantCommodityRepository
from app.services.commodities.schemas.create_tenant_commodity_mapping import (
    CreateTenantCommodityMappingRequest,
    CreateTenantCommodityMappingResponse,
    CommodityNode,
)
from app.services.commodities.schemas.tenant_commodity_mapping_schema import TenantCommodityMappingCreate
from app.services.commodities.models.tenant_commodity import TenantCommodity
from app.constants.enums.commodity_enums import TenantCommodityMappingSelectionState, TenantCommodityType


class CreateTenantCommodityMapping(AsyncBaseCommand):
    def __init__(self, request_dto: CreateTenantCommodityMappingRequest, db_session: AsyncSession):
        super().__init__(db_session=db_session)
        self.request_dto = request_dto
        self.mapping_repo = TenantCommodityMappingRepository(db_session=db_session)
        self.commodity_repo = TenantCommodityRepository(db_session=db_session)
        self._ref_rows_map = {}

    async def execute(self) -> CreateTenantCommodityMappingResponse:
        try:
            mapping_payload = self.request_dto.mappings or {}
            group_id = int(self.request_dto.commodity_group_id)
            referenced_ids = set()

            def collect_ids(node_map):
                for k, node in (node_map or {}).items():
                    try:
                        referenced_ids.add(int(k))
                    except Exception:
                        continue
                    collect_ids(node.included_ids or {})
                    collect_ids(node.excluded_ids or {})

            collect_ids(mapping_payload)

            if referenced_ids:
                q = select(TenantCommodity).where(TenantCommodity.id.in_(list(referenced_ids)))
                resp = await self.db_session.execute(q)
                for row in resp.scalars().all():
                    self._ref_rows_map[int(row.id)] = row

            all_dtos = []

            for root_id_str, root_node in (mapping_payload or {}).items():
                try:
                    root_id = int(root_id_str)
                except Exception:
                    continue

                root_state = self._node_state(root_node)
                root_display_value = (
                    TenantCommodityMappingSelectionState.ALL_SELECTED.value
                    if root_state == "all_selected"
                    else TenantCommodityMappingSelectionState.PARTIALLY_SELECTED.value
                    if root_state == "partially_selected"
                    else TenantCommodityMappingSelectionState.UNSELECTED.value
                )

                include_nodes, exclude_nodes, explicit_nodes = self._flatten_nodes_for_root(root_id, root_node)

                if not include_nodes and root_state == "partially_selected":
                    include_nodes = [{
                        "ref_id": root_id,
                        "node_type": (root_node.type or "").lower(),
                        "state": root_state,
                        "depth": 0,
                        "node": root_node,
                        "from_excluded": False,
                    }]

                include_primary_clauses = []
                reinclude_clauses = []
                for n in include_nodes:
                    clause = self._node_scope_clause(n["ref_id"], n["node_type"])
                    if clause is not None:
                        if n.get("from_excluded"):
                            reinclude_clauses.append(clause)
                        else:
                            include_primary_clauses.append(clause)

                exclude_clauses = []
                for n in exclude_nodes:
                    clause = self._node_scope_clause(n["ref_id"], n["node_type"])
                    if clause is not None:
                        exclude_clauses.append(clause)

                if not include_primary_clauses and not reinclude_clauses:
                    if root_state == "partially_selected":
                        dto_root = TenantCommodityMappingCreate.model_validate({
                            "tenant_commodity_group_id": group_id,
                            "parent_tenant_commodity_id": root_id,
                            "child_tenant_commodity_id": root_id,
                            "state": "active",
                            "display_state": root_display_value,
                        })
                        all_dtos.append(dto_root)
                    continue

                primary_expr = None
                if include_primary_clauses:
                    primary_expr = or_(*include_primary_clauses)
                if primary_expr is not None and exclude_clauses:
                    primary_expr = and_(primary_expr, ~or_(*exclude_clauses))

                final_expr = None
                if primary_expr is not None and reinclude_clauses:
                    final_expr = or_(primary_expr, or_(*reinclude_clauses))
                elif primary_expr is not None:
                    final_expr = primary_expr
                elif reinclude_clauses:
                    final_expr = or_(*reinclude_clauses)

                if final_expr is None:
                    if root_state == "partially_selected":
                        dto_root = TenantCommodityMappingCreate.model_validate({
                            "tenant_commodity_group_id": group_id,
                            "parent_tenant_commodity_id": root_id,
                            "child_tenant_commodity_id": root_id,
                            "state": "active",
                            "display_state": root_display_value,
                            "level": (self._ref_rows_map.get(root_id).level if self._ref_rows_map.get(root_id) else None)
                        })
                        all_dtos.append(dto_root)
                    continue

                q = select(TenantCommodity).where(final_expr)
                res = await self.db_session.execute(q)
                rows = res.scalars().all()

                if rows:
                    nodes_for_decision = sorted(include_nodes + exclude_nodes, key=lambda x: x["depth"], reverse=True)

                    for row in rows:
                        matched_state = None
                        for n in nodes_for_decision:
                            if self._node_covers_row(n["ref_id"], n["node_type"], row):
                                if n.get("state") is not None:
                                    matched_state = n.get("state")
                                    break
                                else:
                                    continue

                        final_state = matched_state or root_state or "unselected"
                        display_value = (
                            TenantCommodityMappingSelectionState.ALL_SELECTED.value
                            if final_state == "all_selected"
                            else TenantCommodityMappingSelectionState.PARTIALLY_SELECTED.value
                            if final_state == "partially_selected"
                            else TenantCommodityMappingSelectionState.UNSELECTED.value
                        )

                        dto = TenantCommodityMappingCreate.model_validate({
                            "tenant_commodity_group_id": group_id,
                            "parent_tenant_commodity_id": root_id,
                            "child_tenant_commodity_id": int(row.id),
                            "state": "active",
                            "display_state": display_value,
                            "level": (row.level if getattr(row, "level", None) is not None else None)
                        })
                        all_dtos.append(dto)

                if root_state == "partially_selected":
                    dto_root = TenantCommodityMappingCreate.model_validate({
                        "tenant_commodity_group_id": group_id,
                        "parent_tenant_commodity_id": root_id,
                        "child_tenant_commodity_id": root_id,
                        "state": "active",
                        "display_state": root_display_value,
                        "level": (self._ref_rows_map.get(root_id).level if self._ref_rows_map.get(root_id) else None)
                    })
                    all_dtos.append(dto_root)

                for n in explicit_nodes:
                    st = n.get("state")
                    if st in ("partially_selected", "all_selected"):
                        ref_id = n["ref_id"]
                        ref_row = self._ref_rows_map.get(ref_id)
                        display_value = (
                            TenantCommodityMappingSelectionState.ALL_SELECTED.value
                            if st == "all_selected"
                            else TenantCommodityMappingSelectionState.PARTIALLY_SELECTED.value
                        )
                        dto_mid = TenantCommodityMappingCreate.model_validate({
                            "tenant_commodity_group_id": group_id,
                            "parent_tenant_commodity_id": root_id,
                            "child_tenant_commodity_id": ref_id,
                            "state": "active",
                            "display_state": display_value,
                            "level": (ref_row.level if ref_row else None)
                        })
                        all_dtos.append(dto_mid)

            unique = self._dedupe_dtos(all_dtos)
            created = await self.mapping_repo.bulk_create_mappings(unique)

            response = CreateTenantCommodityMappingResponse.model_validate({
                "tenant_commodity_group_id": group_id,
                "created_count": len(created),
                "skipped_count": max(0, len(unique) - len(created)),
            })
            return response

        except SQLAlchemyError as e:
            raise AppDatabaseError(message="DB error while creating mappings", details={"error": str(e)}) from e

    def _flatten_nodes_for_root(self, root_id, root_node):
        include_nodes = []
        exclude_nodes = []
        explicit_nodes = []
        stack = [{"node": root_node, "id": root_id, "depth": 0, "is_excl": False, "from_excluded": False}]

        while stack:
            item = stack.pop()
            node_obj = item["node"]
            nid = item["id"]
            depth = item["depth"]
            is_excl = item["is_excl"]
            from_excl_flag = item.get("from_excluded", False)

            node_type = (node_obj.type or "").lower()
            state = self._node_state(node_obj)
            inc_map = node_obj.included_ids or {}
            exc_map = node_obj.excluded_ids or {}

            if state is not None:
                explicit_nodes.append({"ref_id": nid, "node_type": node_type, "state": state, "depth": depth, "node": node_obj, "from_excluded": from_excl_flag})

            if is_excl:
                entry = {"ref_id": nid, "node_type": node_type, "state": state, "depth": depth, "node": node_obj}
                exclude_nodes.append(entry)
                if inc_map:
                    for child_id_str, child_node in inc_map.items():
                        try:
                            cid = int(child_id_str)
                        except Exception:
                            continue
                        stack.append({"node": child_node, "id": cid, "depth": depth + 1, "is_excl": True, "from_excluded": True})
                if exc_map:
                    for excl_id_str, excl_node in exc_map.items():
                        try:
                            eid = int(excl_id_str)
                        except Exception:
                            continue
                        stack.append({"node": excl_node, "id": eid, "depth": depth + 1, "is_excl": True, "from_excluded": False})
                continue

            entry = {"ref_id": nid, "node_type": node_type, "state": state, "depth": depth, "node": node_obj, "from_excluded": from_excl_flag}
            if (state == "all_selected") or (state == "partially_selected" and not inc_map):
                include_nodes.append(entry)
            else:
                if inc_map:
                    for child_id_str, child_node in inc_map.items():
                        try:
                            cid = int(child_id_str)
                        except Exception:
                            continue
                        stack.append({"node": child_node, "id": cid, "depth": depth + 1, "is_excl": False, "from_excluded": from_excl_flag})

            if exc_map:
                for excl_id_str, excl_node in exc_map.items():
                    try:
                        eid = int(excl_id_str)
                    except Exception:
                        continue
                    stack.append({"node": excl_node, "id": eid, "depth": depth + 1, "is_excl": True, "from_excluded": False})

        return include_nodes, exclude_nodes, explicit_nodes

    def _node_scope_clause(self, ref_id, node_type):
        ref_row = self._ref_rows_map.get(int(ref_id))
        t = (node_type or "").lower()

        if not ref_row:
            return TenantCommodity.id == ref_id

        if t == TenantCommodityType.SECTION.value:
            if ref_row.section is None:
                return TenantCommodity.id == ref_id
            return TenantCommodity.section == ref_row.section

        if t == TenantCommodityType.CHAPTER.value:
            clauses = []
            if ref_row.section is not None:
                clauses.append(TenantCommodity.section == ref_row.section)
            if ref_row.chapter is not None:
                clauses.append(TenantCommodity.chapter == ref_row.chapter)
            return and_(*clauses) if clauses else (TenantCommodity.id == ref_id)

        if t == TenantCommodityType.HEADING.value:
            clauses = []
            if ref_row.section is not None:
                clauses.append(TenantCommodity.section == ref_row.section)
            if ref_row.chapter is not None:
                clauses.append(TenantCommodity.chapter == ref_row.chapter)
            if ref_row.heading is not None:
                clauses.append(TenantCommodity.heading == ref_row.heading)
            return and_(*clauses) if clauses else (TenantCommodity.id == ref_id)

        if t == TenantCommodityType.SUB_HEADING.value:
            clauses = []
            if ref_row.section is not None:
                clauses.append(TenantCommodity.section == ref_row.section)
            if ref_row.chapter is not None:
                clauses.append(TenantCommodity.chapter == ref_row.chapter)
            if ref_row.heading is not None:
                clauses.append(TenantCommodity.heading == ref_row.heading)
            if ref_row.sub_heading is not None:
                clauses.append(TenantCommodity.sub_heading == ref_row.sub_heading)
            return and_(*clauses) if clauses else (TenantCommodity.id == ref_id)

        return TenantCommodity.id == ref_id

    def _node_covers_row(self, ref_id, node_type, row):
        if int(ref_id) == int(row.id):
            return True
        ref_row = self._ref_rows_map.get(int(ref_id))
        if not ref_row:
            return False

        t = (node_type or "").lower()
        if t == "section":
            return ref_row.section is not None and ref_row.section == row.section

        if t == "chapter":
            if ref_row.chapter is None or row.chapter is None:
                return False
            if ref_row.chapter != row.chapter:
                return False
            if ref_row.section is not None:
                return ref_row.section == row.section
            return True

        if t == "heading":
            if ref_row.heading is None or row.heading is None:
                return False
            if ref_row.heading != row.heading:
                return False
            if ref_row.chapter is not None and row.chapter is not None and ref_row.chapter != row.chapter:
                return False
            if ref_row.section is not None and row.section is not None and ref_row.section != row.section:
                return False
            return True

        if t in ("sub_heading", "sub-heading"):
            if ref_row.sub_heading is None or row.sub_heading is None:
                return False
            if ref_row.sub_heading != row.sub_heading:
                return False
            if ref_row.heading is not None and row.heading is not None and ref_row.heading != row.heading:
                return False
            if ref_row.chapter is not None and row.chapter is not None and ref_row.chapter != row.chapter:
                return False
            if ref_row.section is not None and row.section is not None and ref_row.section != row.section:
                return False
            return True

        return False

    def _node_state(self, node):
        if not node:
            return None
        st = node.state
        if st is not None:
            try:
                v = getattr(st, "value", st)
                return str(v).lower() if v is not None else None
            except Exception:
                return str(st).lower()
        if node.all_selected is True:
            return "all_selected"
        if node.all_selected is False:
            return "partially_selected"
        return None

    def _dedupe_dtos(self, dtos):
        seen = set()
        unique = []
        for dto in dtos:
            parent = getattr(dto, "parent_tenant_commodity_id", None)
            key = (dto.tenant_commodity_group_id, parent, dto.child_tenant_commodity_id)
            if key not in seen:
                seen.add(key)
                unique.append(dto)
        return unique
