from pydantic import Field, computed_field
from utility_app.constants.enums.location_enums import LocationFacilityType, LocationType
from utility_app.services.locations.schemas.list_locations import ListLocationsRequestDto

from app.extensions.base_schema import BaseSchema


class TenantLocationIdSchema(BaseSchema):
    id: int
    utility_location_id: int | None = None


class BaseTenantLocation(BaseSchema):
    name: str
    display_name: str
    type: LocationType
    facility_type: LocationFacilityType | None = None
    latitude: float | None = None
    longitude: float | None = None
    country_code: str | None = None
    mobile_country_code: str | None = None
    continent_id: int | None = None
    country_id: int | None = None
    region_id: int | None = None
    sub_region_id: int | None = None
    locality_id: int | None = None
    sub_locality_id: int | None = None
    city_id: int | None = None
    postal_code: str | None = None
    unlo_code: str | None = None
    iata_code: str | None = None
    time_zone: str | None = None
    location_icon: str | None = None
    cluster_location_types: list[str] | None = None
    cluster_type: str | None = None
    utility_location_id: int | None = None
    tags: list[str] | None = None
    tenant_entity_ids: list[int] | None = None


class TenantLocationCreate(BaseTenantLocation):
    pass


class TenantLocationRead(BaseTenantLocation):
    id: int
    utility_location_id: int | None = None


class TenantLocationCreateFromUtility(BaseSchema):
    name: str
    display_name: str
    type: LocationType
    facility_type: LocationFacilityType | None = None
    latitude: float | None = None
    longitude: float | None = None
    country_code: str | None = None
    mobile_country_code: str | None = None
    postal_code: str | None = None
    unlo_code: str | None = None
    iata_code: str | None = None
    time_zone: str | None = None
    location_icon: str | None = None
    utility_location_id: int


class TenantLocationReadSummary(TenantLocationIdSchema):
    name: str
    display_name: str
    type: LocationType
    country_code: str | None = None
    facility_type: LocationFacilityType | None = None
    unlo_code: str | None = None

    # country_flag: str = "https://cdn.onehaul.io/statics/countries/ind.svg"

    @computed_field
    def country_flag(self) -> str:
        country_flags = {
            "AQ": "https://cdn.onehaul.io/statics/countries/ata.svg",
            "AS": "https://cdn.onehaul.io/statics/countries/asm.svg",
            "AW": "https://cdn.onehaul.io/statics/countries/abw.svg",
            "BL": "https://cdn.onehaul.io/statics/countries/blm.svg",
            "BQ": "https://cdn.onehaul.io/statics/countries/bes.svg",
            "CK": "https://cdn.onehaul.io/statics/countries/cok.svg",
            "CW": "https://cdn.onehaul.io/statics/countries/cuw.svg",
            "EH": "https://cdn.onehaul.io/statics/countries/esh.svg",
            "FM": "https://cdn.onehaul.io/statics/countries/fsm.svg",
            "GG": "https://cdn.onehaul.io/statics/countries/ggy.svg",
            "HK": "https://cdn.onehaul.io/statics/countries/hkg.svg",
            "IM": "https://cdn.onehaul.io/statics/countries/imn.svg",
            "JE": "https://cdn.onehaul.io/statics/countries/jey.svg",
            "MF": "https://cdn.onehaul.io/statics/countries/maf.svg",
            "MH": "https://cdn.onehaul.io/statics/countries/mhl.svg",
            "MO": "https://cdn.onehaul.io/statics/countries/mac.svg",
            "NU": "https://cdn.onehaul.io/statics/countries/niu.svg",
            "PS": "https://cdn.onehaul.io/statics/countries/pse.svg",
            "PW": "https://cdn.onehaul.io/statics/countries/plw.svg",
            "SJ": "https://cdn.onehaul.io/statics/countries/sjm.svg",
            "SX": "https://cdn.onehaul.io/statics/countries/sxm.svg",
            "TF": "https://cdn.onehaul.io/statics/countries/atf.svg",
            "CS": "https://cdn.onehaul.io/statics/countries/scg.svg",
            "AN": "https://cdn.onehaul.io/statics/countries/ant.svg",
            "WF": "https://cdn.onehaul.io/statics/countries/wlf.svg",
            "FJ": "https://cdn.onehaul.io/statics/countries/fji.svg",
            "VI": "https://cdn.onehaul.io/statics/countries/vir.svg",
            "UM": "https://cdn.onehaul.io/statics/countries/umi.svg",
            "US": "https://cdn.onehaul.io/statics/countries/usa.svg",
            "TZ": "https://cdn.onehaul.io/statics/countries/tza.svg",
            "LC": "https://cdn.onehaul.io/statics/countries/lca.svg",
            "GB": "https://cdn.onehaul.io/statics/countries/gbr.svg",
            "AE": "https://cdn.onehaul.io/statics/countries/are.svg",
            "KM": "https://cdn.onehaul.io/statics/countries/com.svg",
            "MM": "https://cdn.onehaul.io/statics/countries/mmr.svg",
            "UA": "https://cdn.onehaul.io/statics/countries/ukr.svg",
            "TV": "https://cdn.onehaul.io/statics/countries/tuv.svg",
            "TC": "https://cdn.onehaul.io/statics/countries/tca.svg",
            "TM": "https://cdn.onehaul.io/statics/countries/tkm.svg",
            "TK": "https://cdn.onehaul.io/statics/countries/tkl.svg",
            "TG": "https://cdn.onehaul.io/statics/countries/tgo.svg",
            "NF": "https://cdn.onehaul.io/statics/countries/nfk.svg",
            "HM": "https://cdn.onehaul.io/statics/countries/hmd.svg",
            "CC": "https://cdn.onehaul.io/statics/countries/cck.svg",
            "CX": "https://cdn.onehaul.io/statics/countries/cxr.svg",
            "TW": "https://cdn.onehaul.io/statics/countries/twn.svg",
            "SY": "https://cdn.onehaul.io/statics/countries/syr.svg",
            "CH": "https://cdn.onehaul.io/statics/countries/che.svg",
            "OM": "https://cdn.onehaul.io/statics/countries/omn.svg",
            "VA": "https://cdn.onehaul.io/statics/countries/vat.svg",
            "QA": "https://cdn.onehaul.io/statics/countries/qat.svg",
            "KW": "https://cdn.onehaul.io/statics/countries/kwt.svg",
            "IL": "https://cdn.onehaul.io/statics/countries/isr.svg",
            "ER": "https://cdn.onehaul.io/statics/countries/eri.svg",
            "SS": "https://cdn.onehaul.io/statics/countries/ssd.svg",
            "GS": "https://cdn.onehaul.io/statics/countries/sgs.svg",
            "ZA": "https://cdn.onehaul.io/statics/countries/zaf.svg",
            "SO": "https://cdn.onehaul.io/statics/countries/som.svg",
            "SB": "https://cdn.onehaul.io/statics/countries/slb.svg",
            "VN": "https://cdn.onehaul.io/statics/countries/vnm.svg",
            "SK": "https://cdn.onehaul.io/statics/countries/svk.svg",
            "RS": "https://cdn.onehaul.io/statics/countries/srb.svg",
            "ST": "https://cdn.onehaul.io/statics/countries/stp.svg",
            "VC": "https://cdn.onehaul.io/statics/countries/vct.svg",
            "PM": "https://cdn.onehaul.io/statics/countries/spm.svg",
            "SH": "https://cdn.onehaul.io/statics/countries/shn.svg",
            "RU": "https://cdn.onehaul.io/statics/countries/rus.svg",
            "RO": "https://cdn.onehaul.io/statics/countries/rou.svg",
            "RE": "https://cdn.onehaul.io/statics/countries/reu.svg",
            "ZW": "https://cdn.onehaul.io/statics/countries/zwe.svg",
            "ZM": "https://cdn.onehaul.io/statics/countries/zmb.svg",
            "YE": "https://cdn.onehaul.io/statics/countries/yem.svg",
            "VU": "https://cdn.onehaul.io/statics/countries/vut.svg",
            "UZ": "https://cdn.onehaul.io/statics/countries/uzb.svg",
            "UG": "https://cdn.onehaul.io/statics/countries/uga.svg",
            "TR": "https://cdn.onehaul.io/statics/countries/tur.svg",
            "TN": "https://cdn.onehaul.io/statics/countries/tun.svg",
            "TT": "https://cdn.onehaul.io/statics/countries/tto.svg",
            "SD": "https://cdn.onehaul.io/statics/countries/sdn.svg",
            "PH": "https://cdn.onehaul.io/statics/countries/phl.svg",
            "CG": "https://cdn.onehaul.io/statics/countries/cog.svg",
            "TJ": "https://cdn.onehaul.io/statics/countries/tjk.svg",
            "SR": "https://cdn.onehaul.io/statics/countries/sur.svg",
            "SI": "https://cdn.onehaul.io/statics/countries/svn.svg",
            "SG": "https://cdn.onehaul.io/statics/countries/sgp.svg",
            "SL": "https://cdn.onehaul.io/statics/countries/sle.svg",
            "SC": "https://cdn.onehaul.io/statics/countries/syc.svg",
            "SN": "https://cdn.onehaul.io/statics/countries/sen.svg",
            "RW": "https://cdn.onehaul.io/statics/countries/rwa.svg",
            "PL": "https://cdn.onehaul.io/statics/countries/pol.svg",
            "PE": "https://cdn.onehaul.io/statics/countries/per.svg",
            "PY": "https://cdn.onehaul.io/statics/countries/pry.svg",
            "PA": "https://cdn.onehaul.io/statics/countries/pan.svg",
            "NE": "https://cdn.onehaul.io/statics/countries/ner.svg",
            "NI": "https://cdn.onehaul.io/statics/countries/nic.svg",
            "NA": "https://cdn.onehaul.io/statics/countries/nam.svg",
            "MZ": "https://cdn.onehaul.io/statics/countries/moz.svg",
            "MD": "https://cdn.onehaul.io/statics/countries/mda.svg",
            "MU": "https://cdn.onehaul.io/statics/countries/mus.svg",
            "MT": "https://cdn.onehaul.io/statics/countries/mlt.svg",
            "ML": "https://cdn.onehaul.io/statics/countries/mli.svg",
            "MV": "https://cdn.onehaul.io/statics/countries/mdv.svg",
            "MW": "https://cdn.onehaul.io/statics/countries/mwi.svg",
            "MG": "https://cdn.onehaul.io/statics/countries/mdg.svg",
            "LT": "https://cdn.onehaul.io/statics/countries/ltu.svg",
            "LR": "https://cdn.onehaul.io/statics/countries/lbr.svg",
            "LV": "https://cdn.onehaul.io/statics/countries/lva.svg",
            "XK": "https://cdn.onehaul.io/statics/countries/xkx.svg",
            "KR": "https://cdn.onehaul.io/statics/countries/kor.svg",
            "KI": "https://cdn.onehaul.io/statics/countries/kir.svg",
            "KE": "https://cdn.onehaul.io/statics/countries/ken.svg",
            "KZ": "https://cdn.onehaul.io/statics/countries/kaz.svg",
            "IQ": "https://cdn.onehaul.io/statics/countries/irq.svg",
            "ID": "https://cdn.onehaul.io/statics/countries/idn.svg",
            "IN": "https://cdn.onehaul.io/statics/countries/ind.svg",
            "HN": "https://cdn.onehaul.io/statics/countries/hnd.svg",
            "HT": "https://cdn.onehaul.io/statics/countries/hti.svg",
            "GW": "https://cdn.onehaul.io/statics/countries/gnb.svg",
            "GN": "https://cdn.onehaul.io/statics/countries/gin.svg",
            "GT": "https://cdn.onehaul.io/statics/countries/gtm.svg",
            "GH": "https://cdn.onehaul.io/statics/countries/gha.svg",
            "FR": "https://cdn.onehaul.io/statics/countries/fra.svg",
            "FI": "https://cdn.onehaul.io/statics/countries/fin.svg",
            "EE": "https://cdn.onehaul.io/statics/countries/est.svg",
            "GQ": "https://cdn.onehaul.io/statics/countries/gnq.svg",
            "SV": "https://cdn.onehaul.io/statics/countries/slv.svg",
            "EC": "https://cdn.onehaul.io/statics/countries/ecu.svg",
            "DJ": "https://cdn.onehaul.io/statics/countries/dji.svg",
            "CY": "https://cdn.onehaul.io/statics/countries/cyp.svg",
            "CU": "https://cdn.onehaul.io/statics/countries/cub.svg",
            "HR": "https://cdn.onehaul.io/statics/countries/hrv.svg",
            "CI": "https://cdn.onehaul.io/statics/countries/civ.svg",
            "CR": "https://cdn.onehaul.io/statics/countries/cri.svg",
            "CO": "https://cdn.onehaul.io/statics/countries/col.svg",
            "CL": "https://cdn.onehaul.io/statics/countries/chl.svg",
            "TD": "https://cdn.onehaul.io/statics/countries/tcd.svg",
            "CM": "https://cdn.onehaul.io/statics/countries/cmr.svg",
            "CV": "https://cdn.onehaul.io/statics/countries/cpv.svg",
            "BI": "https://cdn.onehaul.io/statics/countries/bdi.svg",
            "BG": "https://cdn.onehaul.io/statics/countries/bgr.svg",
            "BW": "https://cdn.onehaul.io/statics/countries/bwa.svg",
            "BJ": "https://cdn.onehaul.io/statics/countries/ben.svg",
            "BY": "https://cdn.onehaul.io/statics/countries/blr.svg",
            "AZ": "https://cdn.onehaul.io/statics/countries/aze.svg",
            "AT": "https://cdn.onehaul.io/statics/countries/aut.svg",
            "AM": "https://cdn.onehaul.io/statics/countries/arm.svg",
            "AO": "https://cdn.onehaul.io/statics/countries/ago.svg",
            "AL": "https://cdn.onehaul.io/statics/countries/alb.svg",
            "SM": "https://cdn.onehaul.io/statics/countries/smr.svg",
            "PR": "https://cdn.onehaul.io/statics/countries/pri.svg",
            "MC": "https://cdn.onehaul.io/statics/countries/mco.svg",
            "LI": "https://cdn.onehaul.io/statics/countries/lie.svg",
            "AD": "https://cdn.onehaul.io/statics/countries/and.svg",
            "PT": "https://cdn.onehaul.io/statics/countries/prt.svg",
            "BO": "https://cdn.onehaul.io/statics/countries/bol.svg",
            "PN": "https://cdn.onehaul.io/statics/countries/pcn.svg",
            "CN": "https://cdn.onehaul.io/statics/countries/chn.svg",
            "DZ": "https://cdn.onehaul.io/statics/countries/dza.svg",
            "UY": "https://cdn.onehaul.io/statics/countries/ury.svg",
            "MK": "https://cdn.onehaul.io/statics/countries/mkd.svg",
            "NZ": "https://cdn.onehaul.io/statics/countries/nzl.svg",
            "NC": "https://cdn.onehaul.io/statics/countries/ncl.svg",
            "NP": "https://cdn.onehaul.io/statics/countries/npl.svg",
            "NR": "https://cdn.onehaul.io/statics/countries/nru.svg",
            "MS": "https://cdn.onehaul.io/statics/countries/msr.svg",
            "ME": "https://cdn.onehaul.io/statics/countries/mne.svg",
            "MN": "https://cdn.onehaul.io/statics/countries/mng.svg",
            "MX": "https://cdn.onehaul.io/statics/countries/mex.svg",
            "YT": "https://cdn.onehaul.io/statics/countries/myt.svg",
            "MQ": "https://cdn.onehaul.io/statics/countries/mtq.svg",
            "MY": "https://cdn.onehaul.io/statics/countries/mys.svg",
            "LY": "https://cdn.onehaul.io/statics/countries/lby.svg",
            "LB": "https://cdn.onehaul.io/statics/countries/lbn.svg",
            "LA": "https://cdn.onehaul.io/statics/countries/lao.svg",
            "KG": "https://cdn.onehaul.io/statics/countries/kgz.svg",
            "TO": "https://cdn.onehaul.io/statics/countries/ton.svg",
            "NL": "https://cdn.onehaul.io/statics/countries/nld.svg",
            "TH": "https://cdn.onehaul.io/statics/countries/tha.svg",
            "SE": "https://cdn.onehaul.io/statics/countries/swe.svg",
            "ES": "https://cdn.onehaul.io/statics/countries/esp.svg",
            "SA": "https://cdn.onehaul.io/statics/countries/sau.svg",
            "NO": "https://cdn.onehaul.io/statics/countries/nor.svg",
            "MA": "https://cdn.onehaul.io/statics/countries/mar.svg",
            "LS": "https://cdn.onehaul.io/statics/countries/lso.svg",
            "DK": "https://cdn.onehaul.io/statics/countries/dnk.svg",
            "KH": "https://cdn.onehaul.io/statics/countries/khm.svg",
            "BT": "https://cdn.onehaul.io/statics/countries/btn.svg",
            "BE": "https://cdn.onehaul.io/statics/countries/bel.svg",
            "BH": "https://cdn.onehaul.io/statics/countries/bhr.svg",
            "JP": "https://cdn.onehaul.io/statics/countries/jpn.svg",
            "JM": "https://cdn.onehaul.io/statics/countries/jam.svg",
            "IT": "https://cdn.onehaul.io/statics/countries/ita.svg",
            "PK": "https://cdn.onehaul.io/statics/countries/pak.svg",
            "MR": "https://cdn.onehaul.io/statics/countries/mrt.svg",
            "IR": "https://cdn.onehaul.io/statics/countries/irn.svg",
            "AF": "https://cdn.onehaul.io/statics/countries/afg.svg",
            "IE": "https://cdn.onehaul.io/statics/countries/irl.svg",
            "WS": "https://cdn.onehaul.io/statics/countries/wsm.svg",
            "PG": "https://cdn.onehaul.io/statics/countries/png.svg",
            "IS": "https://cdn.onehaul.io/statics/countries/isl.svg",
            "HJ": "https://cdn.onehaul.io/statics/countries/hun.svg",
            "GR": "https://cdn.onehaul.io/statics/countries/grc.svg",
            "JO": "https://cdn.onehaul.io/statics/countries/jor.svg",
            "GF": "https://cdn.onehaul.io/statics/countries/guf.svg",
            "GU": "https://cdn.onehaul.io/statics/countries/gum.svg",
            "GP": "https://cdn.onehaul.io/statics/countries/glp.svg",
            "GD": "https://cdn.onehaul.io/statics/countries/grd.svg",
            "GL": "https://cdn.onehaul.io/statics/countries/grl.svg",
            "LU": "https://cdn.onehaul.io/statics/countries/lux.svg",
            "GI": "https://cdn.onehaul.io/statics/countries/gib.svg",
            "GE": "https://cdn.onehaul.io/statics/countries/geo.svg",
            "GM": "https://cdn.onehaul.io/statics/countries/gmb.svg",
            "GA": "https://cdn.onehaul.io/statics/countries/gab.svg",
            "PF": "https://cdn.onehaul.io/statics/countries/pyf.svg",
            "BR": "https://cdn.onehaul.io/statics/countries/bra.svg",
            "KN": "https://cdn.onehaul.io/statics/countries/kna.svg",
            "NG": "https://cdn.onehaul.io/statics/countries/nga.svg",
            "DE": "https://cdn.onehaul.io/statics/countries/deu.svg",
            "ET": "https://cdn.onehaul.io/statics/countries/eth.svg",
            "FO": "https://cdn.onehaul.io/statics/countries/fro.svg",
            "FK": "https://cdn.onehaul.io/statics/countries/flk.svg",
            "SZ": "https://cdn.onehaul.io/statics/countries/swz.svg",
            "DO": "https://cdn.onehaul.io/statics/countries/dom.svg",
            "DM": "https://cdn.onehaul.io/statics/countries/dma.svg",
            "LK": "https://cdn.onehaul.io/statics/countries/lka.svg",
            "TL": "https://cdn.onehaul.io/statics/countries/tls.svg",
            "CD": "https://cdn.onehaul.io/statics/countries/cod.svg",
            "KP": "https://cdn.onehaul.io/statics/countries/prk.svg",
            "CZ": "https://cdn.onehaul.io/statics/countries/cze.svg",
            "MP": "https://cdn.onehaul.io/statics/countries/mnp.svg",
            "BS": "https://cdn.onehaul.io/statics/countries/bhs.svg",
            "AU": "https://cdn.onehaul.io/statics/countries/aus.svg",
            "GY": "https://cdn.onehaul.io/statics/countries/guy.svg",
            "CF": "https://cdn.onehaul.io/statics/countries/caf.svg",
            "KY": "https://cdn.onehaul.io/statics/countries/cym.svg",
            "CA": "https://cdn.onehaul.io/statics/countries/can.svg",
            "BF": "https://cdn.onehaul.io/statics/countries/bfa.svg",
            "BN": "https://cdn.onehaul.io/statics/countries/brn.svg",
            "VG": "https://cdn.onehaul.io/statics/countries/vgb.svg",
            "IO": "https://cdn.onehaul.io/statics/countries/iot.svg",
            "BV": "https://cdn.onehaul.io/statics/countries/bvt.svg",
            "BA": "https://cdn.onehaul.io/statics/countries/bih.svg",
            "VE": "https://cdn.onehaul.io/statics/countries/ven.svg",
            "BM": "https://cdn.onehaul.io/statics/countries/bmu.svg",
            "BZ": "https://cdn.onehaul.io/statics/countries/blz.svg",
            "BB": "https://cdn.onehaul.io/statics/countries/brb.svg",
            "BD": "https://cdn.onehaul.io/statics/countries/bgd.svg",
            "AR": "https://cdn.onehaul.io/statics/countries/arg.svg",
            "EG": "https://cdn.onehaul.io/statics/countries/egy.svg",
            "AG": "https://cdn.onehaul.io/statics/countries/atg.svg",
            "AI": "https://cdn.onehaul.io/statics/countries/aia.svg",
            "AX": "https://cdn.onehaul.io/statics/countries/ala.svg"
        }

        flag = country_flags.get(self.country_code, None)

        return flag


class ListTenantLocationRead(TenantLocationIdSchema):
    type: LocationType
    facility_type: LocationFacilityType | None = None
    postal_code: str | None = None
    name: str
    display_name: str
    unlo_code: str | None = None
    country_code: str | None = None
    location_icon: str | None = None
    region: TenantLocationReadSummary | None = Field(default=None, exclude=True)
    sub_region: TenantLocationReadSummary | None = Field(default=None, exclude=True)
    country: TenantLocationReadSummary | None = None
    cluster_location_types: str | list[str] | None = None
    cluster_type: str | list[str] | None = None
    tags: str | list[str] | None = None

    @computed_field
    @property
    def region_display_code(self) -> str | None:
        # return self.region.display_code if self.region else None
        return "REX"

    @computed_field
    @property
    def sub_region_display_name(self) -> str | None:
        return self.sub_region.display_name if self.sub_region else 'Ex Sub Region'


class TenantLocationWithCountryRead(BaseSchema):
    id: int
    name: str
    display_name: str
    country_id: int | None = None
    type: LocationType
    facility_type: LocationFacilityType | None = None
    country: TenantLocationReadSummary | None = None
    cluster_location_types: str | list[str] | None = None
    cluster_type: str | list[str] | None = None
    
class TenantLocationRequestDto(ListLocationsRequestDto):
    utility_location_id: int | None = None

