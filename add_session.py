#!/usr/bin/env python3
"""
CLI tool for adding surf sessions to the database
"""

import sys
import uuid
from datetime import datetime
from surf_sessions import add_session, list_sessions
import argparse


def add_session_cli():
    """Interactive CLI for adding a surf session"""
    parser = argparse.ArgumentParser(
        description='Add a surf session to the database')
    parser.add_argument('--date', help='Session date (YYYY-MM-DD)',
                        default=datetime.now().strftime('%Y-%m-%d'))
    parser.add_argument('--location', required=True, help='Surf spot location')
    parser.add_argument('--wave-height', type=float,
                        required=True, help='Wave height in feet')
    parser.add_argument('--wave-period', type=float,
                        required=True, help='Wave period in seconds')
    parser.add_argument('--wind-speed', type=float,
                        required=True, help='Wind speed in mph')
    parser.add_argument('--wind-direction', required=True,
                        help='Wind direction (N, NE, E, SE, S, SW, W, NW)')
    parser.add_argument('--board-length', type=float,
                        required=True, help='Board length in feet')
    parser.add_argument('--board-type', required=True,
                        help='Board type (shortboard, longboard, funboard, etc.)')
    parser.add_argument('--rights', type=int, default=0,
                        help='Number of right-hand waves caught')
    parser.add_argument('--lefts', type=int, default=0,
                        help='Number of left-hand waves caught')
    parser.add_argument('--wipeouts', type=int, default=0,
                        help='Number of wipeouts')
    parser.add_argument('--session-length', type=int,
                        required=True, help='Session duration in minutes')
    parser.add_argument('--notes', default='',
                        help='Optional notes about the session')

    args = parser.parse_args()

    session_data = {
        'session_id': str(uuid.uuid4()),
        'date': args.date,
        'location': args.location,
        'wave_height': args.wave_height,
        'wave_period': args.wave_period,
        'wind_speed': args.wind_speed,
        'wind_direction': args.wind_direction,
        'board_length': args.board_length,
        'board_type': args.board_type,
        'num_rights': args.rights,
        'num_lefts': args.lefts,
        'num_wipeouts': args.wipeouts,
        'session_length': args.session_length,
        'notes': args.notes
    }

    add_session(session_data)

    total_waves = args.rights + args.lefts
    print(f"✅ Successfully added surf session:")
    print(f"   📅 Date: {args.date}")
    print(f"   📍 Location: {args.location}")
    print(f"   🌊 Waves: {args.wave_height}ft @ {args.wave_period}s")
    print(f"   💨 Wind: {args.wind_speed}mph {args.wind_direction}")
    print(f"   🏄 Board: {args.board_length}ft {args.board_type}")
    print(
        f"   🏄‍♂️ Performance: {total_waves} waves caught, {args.wipeouts} wipeouts")
    print(f"   ⏱️  Duration: {args.session_length} minutes")
    if args.notes:
        print(f"   📝 Notes: {args.notes}")

    total_sessions = len(list_sessions())
    print(f"\n📊 Total sessions in database: {total_sessions}")


def interactive_add():
    """Interactive session entry"""
    print("🏄 Surf Session Logger")
    print("=" * 30)

    # Get session details interactively
    date = input(
        f"Date (YYYY-MM-DD) [{datetime.now().strftime('%Y-%m-%d')}]: ").strip()
    if not date:
        date = datetime.now().strftime('%Y-%m-%d')

    location = input("Location: ").strip()
    wave_height = float(input("Wave height (ft): "))
    wave_period = float(input("Wave period (s): "))
    wind_speed = float(input("Wind speed (mph): "))
    wind_direction = input(
        "Wind direction (N/NE/E/SE/S/SW/W/NW): ").strip().upper()
    board_length = float(input("Board length (ft): "))
    board_type = input("Board type: ").strip()
    num_rights = int(input("Rights caught [0]: ") or "0")
    num_lefts = int(input("Lefts caught [0]: ") or "0")
    num_wipeouts = int(input("Wipeouts [0]: ") or "0")
    session_length = int(input("Session length (minutes): "))
    notes = input("Notes (optional): ").strip()

    session_data = {
        'session_id': str(uuid.uuid4()),
        'date': date,
        'location': location,
        'wave_height': wave_height,
        'wave_period': wave_period,
        'wind_speed': wind_speed,
        'wind_direction': wind_direction,
        'board_length': board_length,
        'board_type': board_type,
        'num_rights': num_rights,
        'num_lefts': num_lefts,
        'num_wipeouts': num_wipeouts,
        'session_length': session_length,
        'notes': notes
    }

    add_session(session_data)

    total_waves = num_rights + num_lefts
    print(f"\n✅ Session added successfully!")
    print(f"   Total waves: {total_waves}, Wipeouts: {num_wipeouts}")
    print(
        f"   Success rate: {total_waves/(total_waves + num_wipeouts)*100:.1f}%" if total_waves + num_wipeouts > 0 else "")

    total_sessions = len(list_sessions())
    print(f"   Total sessions in database: {total_sessions}")


def list_sessions_cli():
    """List all sessions"""
    sessions = list_sessions()
    if not sessions:
        print("No surf sessions found in database.")
        return

    print(f"🏄 Found {len(sessions)} surf sessions:")
    print("=" * 80)

    for session in sessions:
        total_waves = session['num_rights'] + session['num_lefts']
        success_rate = total_waves / \
            (total_waves + session['num_wipeouts']) * \
            100 if total_waves + session['num_wipeouts'] > 0 else 0

        print(f"📅 {session['date']} | 📍 {session['location']}")
        print(
            f"   🌊 {session['wave_height']}ft @ {session['wave_period']}s | 💨 {session['wind_speed']}mph {session['wind_direction']}")
        print(
            f"   🏄 {session['board_length']}ft {session['board_type']} | 🏄‍♂️ {total_waves} waves, {session['num_wipeouts']} wipeouts ({success_rate:.1f}%)")
        if session['notes']:
            print(f"   📝 {session['notes']}")
        print()


def main():
    if len(sys.argv) == 1:
        # No arguments - run interactive mode
        interactive_add()
    elif sys.argv[1] == 'list':
        list_sessions_cli()
    elif sys.argv[1] == 'add':
        # Remove 'add' from args and parse the rest
        sys.argv.pop(1)
        add_session_cli()
    else:
        print("Usage:")
        print("  python add_session.py                    # Interactive mode")
        print("  python add_session.py list               # List all sessions")
        print(
            "  python add_session.py add [options]      # Add session with CLI args")
        print("  python add_session.py add --help         # Show CLI options")


if __name__ == "__main__":
    main()
