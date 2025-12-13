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


def find_database_yml(max_levels=6):
    """Search upward from this script's directory for a `database.yml` file.
    Returns the first matching absolute path or the original relative fallback (two-levels up) for compatibility.
    """
    start = os.path.abspath(os.path.dirname(__file__))
    cur = start
    for _ in range(max_levels):
        candidate = os.path.join(cur, 'database.yml')
        if os.path.exists(candidate):
            return candidate
        # move one level up
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    # fallback: previous behavior (app/database.yml)
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database.yml')

# Resolve database.yml path by searching upward from the script location
DB_YML_PATH = find_database_yml()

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
        'db_name': 'onehaul_utility',
        'db_user': 'postgres',
        'db_password': 'changeme',
        'db_host': 'localhost',
        'db_port': 5432,
    },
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


def run_psql_restore(conn, in_file):
    """Restore a plain-SQL dump using psql. We pass ON_ERROR_STOP to fail fast on SQL errors.
    If the file is not plain SQL (custom format), callers should use pg_restore instead.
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
        '-v', 'ON_ERROR_STOP=1',
        '-f', in_file,
    ]
    print('\nRunning psql restore: ' + ' '.join(cmd))
    result = subprocess.run(cmd, env=env)
    if result.returncode != 0:
        print(f"psql exited with code {result.returncode}")
    return result.returncode == 0


def run_pg_restore(conn, in_file):
    """Restore a custom-format dump using pg_restore and apply --clean --if-exists --no-owner --no-acl.
    This will drop existing objects and recreate them from the dump.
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
        in_file,
    ]
    print('\nRunning pg_restore: ' + ' '.join(cmd))
    result = subprocess.run(cmd, env=env)
    if result.returncode != 0:
        print(f"pg_restore exited with code {result.returncode}")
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
            # and apply --clean/--if-exists/--no-owner/--no-acl reliably.
            dump_extra_args = ['-F', 'c', '--schema-only']
            break
        if dtype in ('', '2'):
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

    # Choose restore method based on dump format
    if use_pg_restore:
        ok = run_pg_restore(tgt_conn, out_path)
    else:
        # plain SQL: use psql
        ok = run_psql_restore(tgt_conn, out_path)
    if not ok:
        print('psql restore failed.')
        sys.exit(1)

    print('\nRestore completed successfully.')
    print(f'Dump file kept at: {out_path}')


if __name__ == '__main__':
    main()


#
# docker run --name local_utility \
#   -e POSTGRES_PASSWORD=pass123 \
#   -e POSTGRES_USER=postgres \
#   -e POSTGRES_DB=postgres \
#   -p 5432:5432 \
#   -d postgres:latest

