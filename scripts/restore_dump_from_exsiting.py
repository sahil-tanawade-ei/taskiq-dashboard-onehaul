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
import re
import tempfile

DB_YML_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database.yml')


TARGETS = {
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
        'db_port': 5432,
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
    Returns (success: bool, stderr_text: str).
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
    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if result.returncode != 0:
        # Print brief message and return stderr to the caller for inspection
        print(f"pg_restore exited with code {result.returncode}")
        if result.stderr:
            print(result.stderr.strip())
        return (False, result.stderr or '')
    return (True, '')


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
        view_pattern = re.compile(r'(CREATE\s+(?:OR\s+REPLACE\s+)?VIEW\s+([\w."`]+).*?;)', re.IGNORECASE | re.DOTALL)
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


def list_dump_files(dump_dir=None):
    """Return a list of dump files in dump_dir (defaults to ~/database_dumps).
    Recognized extensions: .dump, .backup, .sql, .tar, .gz
    """
    if dump_dir is None:
        dump_dir = os.path.join(os.path.expanduser('~'), 'database_dumps')
    if not os.path.isdir(dump_dir):
        return []
    files = []
    for name in sorted(os.listdir(dump_dir)):
        # ignore hidden files and directories
        if name.startswith('.'):
            continue
        full = os.path.join(dump_dir, name)
        if os.path.isfile(full):
            # basic extension check
            ln = name.lower()
            if ln.endswith(('.dump', '.backup', '.sql', '.tar', '.gz')):
                files.append(full)
    return files


def infer_restore_method_from_filename(path):
    """Return True if the file should be restored with pg_restore (custom format),
    False if it should be restored with psql (plain SQL). We treat .sql as plain SQL and
    most other extensions as pg_restore. The user will be offered an override.
    """
    ln = path.lower()
    if ln.endswith('.sql'):
        return False
    # treat compressed/sql.gz as plain SQL only if endswith .sql.gz
    if ln.endswith('.sql.gz'):
        return False
    # otherwise assume pg_restore-compatible custom file
    return True


def main():
    print("This helper will restore an existing dump file into a target DB (predefined in the script).")

    # List candidate dump files in ~/database_dumps
    default_dir = os.path.join(os.path.expanduser('~'), 'database_dumps')
    print(f"\nLooking for dump files in: {default_dir}")
    dumps = list_dump_files(default_dir)

    if dumps:
        print('\nChoose a dump file to restore:')
        # show relative names for readability
        choices = [os.path.relpath(p, start=default_dir) for p in dumps]
        idx = choose_from_list('Enter number: ', choices)
        if idx is None:
            print('No dump file chosen. Exiting.')
            sys.exit(1)
        dump_path = dumps[idx]
    else:
        print('\nNo dump files found in the default directory.')
        # Prompt user to enter a path to a dump file
        while True:
            p = input('Enter path to dump file (or leave empty to abort): ').strip()
            if not p:
                print('No dump file provided. Exiting.')
                sys.exit(1)
            if os.path.isfile(p):
                dump_path = p
                break
            print('Path not found or not a regular file. Please try again.')

    print(f"\nSelected dump file: {dump_path}")

    # Infer restore method, allow override
    default_use_pg_restore = infer_restore_method_from_filename(dump_path)
    if default_use_pg_restore:
        print('\nDetected dump format: custom/pg_restore (inferred from filename).')
    else:
        print('\nDetected dump format: plain SQL (psql).')
    override = input('Use pg_restore? [y/N] (press Enter to accept detected): ').strip().lower()
    if override in ('y', 'yes'):
        use_pg_restore = True
    elif override in ('n', 'no'):
        use_pg_restore = False
    else:
        use_pg_restore = default_use_pg_restore

    # Prepare targets from embedded TARGETS dict
    available_targets = []
    target_keys_present = []
    for tk, conn in TARGETS.items():
        available_targets.append(f"{tk} -> {conn.get('db_name', '(no db_name)')}")
        target_keys_present.append(tk)

    if not available_targets:
        print('\nNo embedded TARGETS defined in script; cannot proceed.')
        sys.exit(1)

    print('\nChoose target database to restore into:')
    tgt_idx = choose_from_list('Enter number: ', available_targets)
    if tgt_idx is None:
        print('No target chosen. Exiting.')
        sys.exit(1)
    tgt_key = target_keys_present[tgt_idx]
    tgt_conn = TARGETS[tgt_key]

    print(f"\nSelected target: {tgt_key} ({tgt_conn.get('db_name')})")
    proceed = input('Proceed with restore? NOTE: this will execute changes in the target DB. [y/N]: ').strip().lower()
    if proceed not in ('y', 'yes'):
        print('Restore aborted by user.')
        sys.exit(0)

    if not check_tools():
        sys.exit(1)

    # For plain SQL use psql, for custom use pg_restore
    ok = False
    if use_pg_restore:
        # If custom-format restore is chosen, warn about destructive --clean
        print('\nWARNING: Restoring with pg_restore will run --clean --if-exists by default and may drop objects.')
        warn = input('Are you sure you want to continue to restore this dump into the target DB? [y/N]: ').strip().lower()
        if warn not in ('y', 'yes'):
            print('Restore aborted by user because of destructive pg_restore settings.')
            sys.exit(0)

        ok, stderr_text = run_pg_restore(tgt_conn, dump_path)
        if not ok:
            # Detect common pg_restore message indicating file is plain text
            lowered = (stderr_text or '').lower()
            if 'input file appears to be a text format dump' in lowered or 'please use psql' in lowered:
                print('\npg_restore reports the input file is plain text; will offer to retry with psql.')
                resp = input('Retry restore using psql (plain SQL)? [Y/n]: ').strip().lower()
                if resp in ('', 'y', 'yes'):
                    ok = run_psql_restore(tgt_conn, dump_path)
                else:
                    ok = False
            else:
                ok = False
    else:
        # plain SQL
        cont_on_err = False
        choice = input('Restore is plain SQL — continue-on-error during psql restore (less safe)? [y/N]: ').strip().lower()
        if choice in ('y', 'yes'):
            cont_on_err = True
        ok = run_psql_restore(tgt_conn, dump_path, on_error_stop=not cont_on_err)

    if not ok:
        print('Restore failed.')
        sys.exit(1)

    print('\nRestore completed successfully.')
    print(f'Dump file used: {dump_path}')


if __name__ == '__main__':
    main()


#
# docker run --name local_app \
#   -e POSTGRES_PASSWORD=pass123 \
#   -e POSTGRES_USER=local_app \
#   -e POSTGRES_DB=postgres \
#   -p 5432:5432 \
#   -d postgres:latest


#pg_restore -h 127.0.0.1  -U local_app -d postgres   nov_6_primary.dump
