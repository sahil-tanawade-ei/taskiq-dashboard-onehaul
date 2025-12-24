#!/usr/bin/env python3
"""
Simple interactive db dump-and-restore helper.

- Parses `database.yml` in the repo root and lists top-level sections and their `db_name` values.
- Prompts the user to choose which DB to dump (from database.yml entries).
- Prompts the user to choose a target DB to restore into (targets are defined in TARGET_KEYS inside the script).
- Runs `pg_dump` (plain SQL) and restores with `psql`.

Notes:
- This script avoids external YAML libraries by doing a tiny, forgiving parser for the project's `database.yml` format.
- It expects `pg_dump` and `psql` in PATH and will check for them.
- Connection passwords are passed via the PGPASSWORD environment variable.

Usage: run from repo root:
  ./scripts/db_dump_restore.py

"""

import os
import sys
import subprocess
import shutil
import datetime
import re
import tempfile

DB_YML_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database.yml')

# Define target databases and their credentials inside this script.
# Edit these entries to control which targets are offered for restore.
# Storing credentials in script is convenient for local/dev use but treat this file as sensitive.
TARGETS = {
    # Example entry:
    # 'local_db_primary': {
    #     'db_name': 'onehaul_dev',
    #     'db_user': 'postgres',
    #     'db_password': 'postgres',
    #     'db_host': 'localhost',
    #     'db_port': 5432,
    # },
    # Add your target credentials below. Keys become the option names presented to the user.
    'local_utility_db': {
        'db_name': 'postgres',
        'db_user': 'utility_user',
        'db_password': 'pass123',
        'db_host': '127.0.0.1',
        'db_port': 5433,
    },
    'local_primary_db': {
        'db_name': 'postgres',
        'db_user': 'local_app',
        'db_password': 'pass123',
        'db_host': '127.0.0.1',
        'db_port': 5434,
    },
    'demo_primary_db':
        {
            'db_host': 'ec2-13-201-172-223.ap-south-1.compute.amazonaws.com',
            'db_port': 5432,
            'db_name': 'demo_app_database',
            'db_user': 'demo_app_user',
            'db_password': 'GexmY899ot23f0Rr',
        }
}


def parse_database_yml(path):
    """Parse a very small subset of YAML used in database.yml into a dict.
    Returns: { section_name: { key: value, ... }, ... }
    Ignores commented lines and empty lines.
    """
    if not os.path.exists(path):
        print(f"database.yml not found at {path}")
        return {}

    data = {}
    current = None
    with open(path, 'r', encoding='utf-8') as f:
        for raw in f:
            line = raw.rstrip('\n')
            stripped = line.strip()
            if not stripped or stripped.startswith('#'):
                continue
            # detect new section: starts at column 0 and ends with ':'
            if line and not line.startswith(' ') and stripped.endswith(':'):
                current = stripped[:-1]
                data[current] = {}
                continue
            # otherwise expect an indented key: value
            if current and ':' in stripped:
                key, val = stripped.split(':', 1)
                key = key.strip()
                val = val.strip()
                # remove surrounding quotes if present
                if val.startswith(('"', "'")) and val.endswith(('"', "'")) and len(val) >= 2:
                    val = val[1:-1]
                data[current][key] = val
    return data


def choose_from_list(prompt, items):
    """Display numbered list and read user selection (1-based index)."""
    if not items:
        print("No items to choose from.")
        return None
    for i, item in enumerate(items, start=1):
        print(f"{i}) {item}")
    while True:
        choice = input(prompt).strip()
        if not choice:
            print("Please enter a number from the list.")
            continue
        if not choice.isdigit():
            print("Please enter a number.")
            continue
        idx = int(choice)
        if 1 <= idx <= len(items):
            return idx - 1
        print("Number out of range.")


def check_tools():
    for tool in ('pg_dump', 'psql', 'pg_restore'):
        if not shutil.which(tool):
            print(f"Error: required tool '{tool}' not found in PATH. Please install PostgreSQL client tools.")
            return False
    return True


def run_pg_dump(conn, out_file, extra_args=None):
    """Run pg_dump with optional extra_args (list of strings).    By default this enforces plain SQL output (--format=plain) so the produced file can be restored with psql.
    If the caller supplies a format flag ('-F' or '--format') in extra_args, that will be respected.
    extra_args can include flags like '--schema-only', '-t table', '--exclude-table table', etc.
    """
    env = os.environ.copy()
    if conn.get('db_password'):
        env['PGPASSWORD'] = conn['db_password']

    # Ensure extra_args is a list
    extra_args = list(extra_args or [])

    # If user didn't specify a format, prefer plain SQL so psql can restore it directly
    if not any(a == '-F' or a.startswith('--format') for a in extra_args):
        extra_args.insert(0, '--format=plain')

    cmd = [
        'pg_dump',
        '-h', conn.get('db_host', 'localhost'),
        '-p', str(conn.get('db_port', 5432)),
        '-U', conn.get('db_user', ''),
        '-d', conn.get('db_name', ''),
        '-f', out_file,
    ]
    # append extra args after base args
    cmd.extend(extra_args)

    print('\nRunning pg_dump: ' + ' '.join(cmd))
    result = subprocess.run(cmd, env=env)
    if result.returncode != 0:
        print(f"pg_dump exited with code {result.returncode}")
    return result.returncode == 0


def run_psql_restore(conn, in_file, on_error_stop=True):
    """Restore a plain-SQL dump using psql.

    If on_error_stop is True (default) we pass ON_ERROR_STOP=1 so psql stops at first SQL error.
    If False, we omit ON_ERROR_STOP so psql will continue on SQL errors (useful for best-effort restores
    into a cleaned schema when the dump may reference missing objects). This is less safe and may leave
    a partially-applied restore; the user will be warned.
    """
    env = os.environ.copy()
    if conn.get('db_password'):
        env['PGPASSWORD'] = conn['db_password']

    cmd = [
        'psql',
        '-h', conn.get('db_host', 'localhost'),
        '-p', str(conn.get('db_port', 5432)),
        '-U', conn.get('db_user', ''),
        '-d', conn.get('db_name', ''),
    ]
    if on_error_stop:
        cmd.extend(['-v', 'ON_ERROR_STOP=1'])
    cmd.extend(['-f', in_file])

    print('\nRunning psql restore: ' + ' '.join(cmd))
    result = subprocess.run(cmd, env=env)
    if result.returncode != 0:
        print(f"psql exited with code {result.returncode}")
    return result.returncode == 0


def run_pg_restore(conn, in_file, list_file=None):
    """Restore a custom-format dump using pg_restore and apply --clean --if-exists --no-owner --no-acl.
    If list_file is provided, pass it with -L to pg_restore to control which items are restored.
    """
    env = os.environ.copy()
    if conn.get('db_password'):
        env['PGPASSWORD'] = conn['db_password']

    cmd = [
        'pg_restore',
        '--clean',
        '--if-exists',
        '--no-owner',
        '--no-acl',
        '-h', conn.get('db_host', 'localhost'),
        '-p', str(conn.get('db_port', 5432)),
        '-U', conn.get('db_user', ''),
        '-d', conn.get('db_name', ''),
    ]
    if list_file:
        cmd.extend(['-L', list_file])
    cmd.append(in_file)

    print('\nRunning pg_restore: ' + ' '.join(cmd))
    result = subprocess.run(cmd, env=env)
    if result.returncode != 0:
        print(f"pg_restore exited with code {result.returncode}")
    return result.returncode == 0


def detect_and_build_exclusion_list(dump_file, excluded_tables):
    """For a custom-format dump, extract the schema SQL, detect views that reference any of the
    excluded_tables, and produce an edited pg_restore list file excluding those dependent objects.

    Returns (edited_list_path, dependents) where dependents is a list of object descriptions (e.g. 'VIEW public.vw_name').
    Returns (None, []) on failure or if no dependents found.
    """
    # Create temporary files
    tmp_schema = None
    tmp_list = None
    tmp_edited = None
    try:
        tmp_schema_f = tempfile.NamedTemporaryFile(prefix='schema_', suffix='.sql', delete=False)
        tmp_schema = tmp_schema_f.name
        tmp_schema_f.close()

        tmp_list_f = tempfile.NamedTemporaryFile(prefix='list_', suffix='.txt', delete=False)
        tmp_list = tmp_list_f.name
        tmp_list_f.close()

        # produce schema SQL and list of dump items
        env = os.environ.copy()
        # Use system pg_restore to extract schema (-s) and dump list (-l)
        s_res = subprocess.run(['pg_restore', '-s', '-f', tmp_schema, dump_file], env=env)
        if s_res.returncode != 0:
            return (None, [])
        l_res = subprocess.run(['pg_restore', '-l', dump_file], stdout=open(tmp_list, 'w'), env=env)
        if l_res.returncode != 0:
            return (None, [])

        # Read schema SQL
        with open(tmp_schema, 'r', encoding='utf-8', errors='ignore') as f:
            schema_sql = f.read()

        # Find CREATE VIEW blocks and see if they reference any excluded table names
        # We'll use a regex to capture view name and body until the terminating semicolon.
        view_pattern = re.compile(r'(CREATE\s+(?:OR\s+REPLACE\s+)?VIEW\s+([\w\.\"`]+).*?;)', re.IGNORECASE | re.DOTALL)
        dependents = []
        for m in view_pattern.finditer(schema_sql):
            full_view_sql = m.group(1)
            view_name_token = m.group(2)
            # Normalize view name: remove quotes
            view_name = view_name_token.strip().strip('"`')
            # Check if any excluded table word appears in this view's SQL
            for tbl in excluded_tables:
                # match schema.table or table alone, word boundaries
                if re.search(r'\b' + re.escape(tbl) + r'\b', full_view_sql, re.IGNORECASE):
                    # Record dependent object name in the form used by pg_restore list lines (e.g. 'VIEW public vw_name')
                    # Try to split schema-qualified name
                    if '.' in view_name:
                        schema_part, obj_part = view_name.split('.', 1)
                    else:
                        schema_part = 'public'
                        obj_part = view_name
                    dependents.append((schema_part, obj_part))
                    break

        if not dependents:
            return (None, [])

        # Read original list and remove lines matching these dependent objects
        with open(tmp_list, 'r', encoding='utf-8', errors='ignore') as lf:
            lines = lf.readlines()

        # Build set of tokens to remove e.g. ('VIEW','public','vw_location_hierarchy')
        def normalize_obj_type(objtype):
            return objtype.strip()

        depend_names = set()
        for schema_part, obj_part in dependents:
            depend_names.add((schema_part.lower(), obj_part.lower()))

        edited_lines = []
        removed = []
        for line in lines:
            lower = line.lower()
            keep = True
            for s, o in depend_names:
                # check if both schema and object name appear in the line
                if f' {s} {o}' in lower or f' {s}.{o}' in lower:
                    keep = False
                    removed.append(line.rstrip())
                    break
            if keep:
                edited_lines.append(line)

        if not removed:
            # Nothing matched in the list file; return None
            return (None, [])

        tmp_edited_f = tempfile.NamedTemporaryFile(prefix='list_edited_', suffix='.txt', delete=False)
        tmp_edited = tmp_edited_f.name
        tmp_edited_f.close()
        with open(tmp_edited, 'w', encoding='utf-8') as ef:
            ef.writelines(edited_lines)

        # Map dependents into readable descriptions
        dep_descs = [f'VIEW {s}.{o}' for s, o in dependents]
        return (tmp_edited, dep_descs)
    finally:
        # clean up intermediate schema and list (keep edited list for restore if created)
        try:
            if tmp_schema and os.path.exists(tmp_schema):
                os.remove(tmp_schema)
        except Exception:
            pass
        try:
            if tmp_list and os.path.exists(tmp_list):
                os.remove(tmp_list)
        except Exception:
            pass

def clean_target_db(conn, schema='public'):
    """Destructively drop and recreate a schema on the target database.

    This is a simple, blunt tool: it executes
        DROP SCHEMA <schema> CASCADE; CREATE SCHEMA <schema>;
    via psql. It's destructive and will remove all objects in that schema.

    Returns True on success, False on failure.
    """
    env = os.environ.copy()
    if conn.get('db_password'):
        env['PGPASSWORD'] = conn['db_password']

    sql = f"DROP SCHEMA {schema} CASCADE; CREATE SCHEMA {schema};"
    cmd = [
        'psql',
        '-h', conn.get('db_host', 'localhost'),
        '-p', str(conn.get('db_port', 5432)),
        '-U', conn.get('db_user', ''),
        '-d', conn.get('db_name', ''),
        '-v', 'ON_ERROR_STOP=1',
        '-c', sql,
    ]
    print('\nCleaning target database schema with: ' + ' '.join(cmd))
    print('WARNING: This will irreversibly remove all objects in the schema "{}" of database "{}".'.format(schema, conn.get('db_name')))
    result = subprocess.run(cmd, env=env)
    if result.returncode != 0:
        print(f"Schema cleanup exited with code {result.returncode}")
    return result.returncode == 0


def main():
    print("This helper will dump a database from database.yml and restore it into a target DB (predefined in the script).")

    dbs = parse_database_yml(DB_YML_PATH)
    if not dbs:
        print("No database entries parsed from database.yml. Exiting.")
        sys.exit(1)

    # Build items list showing both key and db_name
    items = []
    keys = []
    for key, val in dbs.items():
        dbname = val.get('db_name', '(no db_name)')
        items.append(f"{key} -> {dbname}")
        keys.append(key)

    print('\nChoose which database to dump (source):')
    src_idx = choose_from_list('Enter number: ', items)
    if src_idx is None:
        sys.exit(1)
    src_key = keys[src_idx]
    src_conn = dbs[src_key]

    # Timestamp (UTC) and dump directory in the user's home directory (e.g. /Users/<you>/database_dumps)
    # Note: user requested the dumps be stored under the users directory rather than the repo root.
    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    home_dir = os.path.expanduser('~')
    dump_dir = os.path.join(home_dir, 'database_dumps')
    os.makedirs(dump_dir, exist_ok=True)
    # Include db name in filename and sanitize it to avoid problematic characters
    db_name_raw = src_conn.get('db_name', src_key)
    safe_db_name = ''.join(c if (c.isalnum() or c in ('-', '_')) else '_' for c in str(db_name_raw))
    # Use .dump extension per request
    out_name = f"{safe_db_name}_{timestamp}.dump"
    out_path = os.path.join(dump_dir, out_name)

    print(f"\nSelected source: {src_key} ({src_conn.get('db_name')})")
    print(f"Dump will be saved to: {out_path}")

    # Ask whether to dump schema only or include data
    print('\nChoose dump type:')
    print('1) Schema only (no data)')
    print('2) Schema + data (full dump)')
    while True:
        dtype = input('Enter number [2]: ').strip()
        if dtype == '1':
            # For schema-only dumps we use the custom format so we can restore with pg_restore
            # and apply --clean/--if-exists/--no-owner--no-acl reliably.
            dump_extra_args = ['-F', 'c', '--schema-only']
            break
        if dtype in ('', '2'):
            # For full dumps, prefer the custom format (pg_restore) which correctly handles
            # ordering and dependencies; but allow the user to pick plain SQL if they want.
            print('\nPreferred dump output format for full dumps:')
            print('1) Custom-format (recommended) - created with -F c and restored with pg_restore')
            print('2) Plain SQL (restored with psql)')
            fmt = input('Enter number [1]: ').strip()
            if fmt in ('', '1'):
                dump_extra_args = ['-F', 'c']
            else:
                dump_extra_args = []
                # ask whether we should include DROP statements in the plain SQL dump
                yn = input('Include DROP statements in the dump (so restore replaces objects)? [y/N]: ').strip().lower()
                if yn in ('y', 'yes'):
                    dump_extra_args.extend(['--clean', '--no-owner', '--no-acl'])
            break
        print('Please enter 1 or 2.')

    # Ask whether to include/exclude tables
    print('\nTable selection options:')
    print('1) All tables')
    print('2) Include only specific tables')
    print('3) Exclude specific tables')
    excluded_tables = []
    while True:
        sel = input('Enter number [1]: ').strip()
        if sel in ('', '1'):
            # all tables, do nothing
            break
        if sel == '2':
            tbls = input('Enter comma-separated table names to INCLUDE (schema.table or table): ').strip()
            tables = [t.strip() for t in tbls.split(',') if t.strip()]
            if not tables:
                print('No tables provided; please enter at least one table.')
                continue
            # for include-only, use -t option for each table
            for t in tables:
                dump_extra_args.extend(['-t', t])
            break
        if sel == '3':
            tbls = input('Enter comma-separated table names to EXCLUDE (schema.table or table): ').strip()
            tables = [t.strip() for t in tbls.split(',') if t.strip()]
            if not tables:
                print('No tables provided; please enter at least one table.')
                continue
            for t in tables:
                dump_extra_args.extend(['--exclude-table', t])
            # record the excluded tables for later dependency analysis
            excluded_tables = tables
            break
        print('Please enter 1, 2, or 3.')

    proceed = input('Proceed with pg_dump? [y/N]: ').strip().lower()
    if proceed not in ('y', 'yes'):
        print('Aborted by user.')
        sys.exit(0)

    if not check_tools():
        sys.exit(1)

    ok = run_pg_dump(src_conn, out_path, extra_args=dump_extra_args)
    if not ok:
        print('pg_dump failed. Aborting.')
        sys.exit(1)
    print('Dump completed successfully.')

    # Decide whether the dump was created in a custom format (pg_restore) or plain SQL (psql)
    use_pg_restore = any(a == '-F' or (a.startswith('--format') and 'plain' not in a) for a in dump_extra_args)

    # If we're going to use pg_restore with --clean, warn the user because it's destructive
    if use_pg_restore:
        print('\nWARNING: The dump is in a non-plain format and will be restored with pg_restore using --clean; this will drop and recreate objects in the target database.')
        warn = input('Are you sure you want to continue to restore this dump into the target DB? [y/N]: ').strip().lower()
        if warn not in ('y', 'yes'):
            print('Restore aborted by user because of destructive pg_restore settings.')
            sys.exit(0)

    # Prepare targets from embedded TARGETS dict (credentials are stored in this script).
    available_targets = []
    target_keys_present = []
    for tk, conn in TARGETS.items():
        available_targets.append(f"{tk} -> {conn.get('db_name', '(no db_name)')}")
        target_keys_present.append(tk)

    # If no TARGETS are defined in the script, fall back to offering parsed DBs as restore targets.
    if not available_targets:
        print('\nNo embedded TARGETS defined in script; offering all parsed DBs as restore targets.')
        available_targets = items
        target_keys_present = keys

    print('\nChoose target database to restore into:')
    tgt_idx = choose_from_list('Enter number: ', available_targets)
    if tgt_idx is None:
        print('No target chosen. Exiting.')
        sys.exit(1)
    tgt_key = target_keys_present[tgt_idx]
    # If we're using embedded targets, pull the connection info from TARGETS; otherwise use parsed dbs.
    if tgt_key in TARGETS:
        tgt_conn = TARGETS[tgt_key]
    else:
        tgt_conn = dbs[tgt_key]

    print(f"\nSelected target: {tgt_key} ({tgt_conn.get('db_name')})")
    proceed = input('Proceed with restore? NOTE: this will execute changes in the target DB. [y/N]: ').strip().lower()
    if proceed not in ('y', 'yes'):
        print('Restore aborted by user.')
        sys.exit(0)

    # Offer to clean the target schema before proceeding (destructive)
    yn = input('Do you want to CLEAR the target schema (drop + recreate schema) BEFORE restoring? This is destructive. [y/N]: ').strip().lower()
    if yn in ('y', 'yes'):
        schema_to_clean = 'public'
        # You could extend this to prompt for a different schema name if needed.
        ok_clean = clean_target_db(tgt_conn, schema=schema_to_clean)
        if not ok_clean:
            print('Schema cleanup failed or was not permitted. Aborting restore.')
            sys.exit(1)

    # Choose restore method based on dump format
    if use_pg_restore:
        # If the dump excluded tables, detect dependent objects (views) that reference them and offer
        # to exclude those dependents from restore using a modified pg_restore list file.
        list_file_to_use = None
        if excluded_tables:
            print('\nDetected that you excluded tables from the dump: ' + ', '.join(excluded_tables))
            print('Scanning dump for dependent objects (views) that reference excluded tables...')
            edited_list, dependents = detect_and_build_exclusion_list(out_path, excluded_tables)
            if dependents:
                print('\nThe following dependent objects reference the excluded tables:')
                for d in dependents:
                    print(' - ' + d)
                print('\nYou have a few choices:')
                print('1) Exclude these dependent objects from the restore (recommended)')
                print('2) Abort now and re-create the dump including the excluded tables')
                print('3) Continue and attempt restore as-is (may error)')
                while True:
                    choice = input('Enter number [1]: ').strip()
                    if choice in ('', '1'):
                        if edited_list:
                            list_file_to_use = edited_list
                            print('Will run pg_restore excluding the dependent objects.')
                        else:
                            print('Could not build an edited list file; proceeding with normal pg_restore.')
                        break
                    if choice == '2':
                        print('Aborting so you can re-create the dump with the required tables included.')
                        sys.exit(0)
                    if choice == '3':
                        print('Proceeding with pg_restore as-is. Expect potential errors.')
                        break
                    print('Please enter 1, 2, or 3.')

        ok = run_pg_restore(tgt_conn, out_path, list_file=list_file_to_use)
    else:
        # plain SQL: use psql
        # If we cleaned the schema and the dump was created with exclusions or has ordering issues,
        # psql may abort on the first error. Offer an advanced option to continue-on-error (less safe).
        cont_on_err = False
        if yn in ('y', 'yes'):
            # user chose to clear the schema; ask whether to continue on errors during plain restore
            choice = input('Restore is plain SQL and you cleared the target schema — some statements may reference missing objects. Continue-on-error during psql restore? This will ignore SQL errors and attempt to apply the rest (unsafe). [y/N]: ').strip().lower()
            if choice in ('y', 'yes'):
                cont_on_err = True

        ok = run_psql_restore(tgt_conn, out_path, on_error_stop=not cont_on_err)

    if not ok:
        print('psql restore failed.')
        sys.exit(1)

    print('\nRestore completed successfully.')
    print(f'Dump file kept at: {out_path}')


if __name__ == '__main__':
    main()


#
# docker run --name local_app \
#   -e POSTGRES_PASSWORD=pass123 \
#   -e POSTGRES_USER=local_app \
#   -e POSTGRES_DB=postgres \
#   -p 5434:5432 \
#   -d postgres:latest


#pg_restore -h 127.0.0.1  -U local_app -d postgres   nov_6_primary.dump
