"""Tile Tempo 1.0 | Plan whole-tick playback for looping Tiled TSJ animations."""
import argparse
import json
from math import gcd
from pathlib import Path

LIMIT = 100_000
DEMO = {"type": "tileset", "tiles": [{"id": 1, "animation": [
    {"tileid": 1, "duration": 220}, {"tileid": 0, "duration": 140}]}]}


def integer(n, low=1, label='value', high=2147483647):
    if type(n) is not int or not low <= n <= high:
        raise ValueError(f'{label} must be an integer from {low} to {high}')
    return n


def plan(frames, hz, remaining=LIMIT):
    integer(hz, 1, 'rate in Hz', 1000)
    if not isinstance(frames, list) or not frames:
        raise ValueError('expected a nonempty animation array')
    ids, durations = [], []
    for n, f in enumerate(frames, 1):
        if not isinstance(f, dict):
            raise ValueError(f'frame {n} must be an object')
        ids.append(integer(f.get('tileid'), 0, f'frame {n} tileid'))
        durations.append(integer(f.get('duration'), 1, f'frame {n} duration'))
    # Integer units of 1/1000 tick avoid accumulating floating-point error.
    units = [ms * hz for ms in durations]
    loop = sum(units)
    period = 1000 // gcd(loop, 1000)
    if period * len(ids) > remaining:
        raise ValueError(f'combined schedule exceeds {LIMIT} holds. Try another rate or a smaller file')
    elapsed = last = error = 0
    skipped = [0] * len(ids)
    holds = []
    for _ in range(period):
        row = []
        for i, duration in enumerate(units):
            elapsed += duration
            edge = (elapsed + 500) // 1000
            row.append(edge - last)
            skipped[i] += edge == last
            error = max(error, abs(edge * 1000 - elapsed))
            last = edge
        holds.append(row)
    return dict(tile_ids=ids, durations_ms=durations, cycles=period,
                total_ticks=last, holds=holds, zero_holds=sum(skipped),
                zero_count_by_frame=skipped, max_error_ms=error / hz,
                individual_rounding_drift_ms=(sum((v+500)//1000 for v in units)*1000-loop)/hz)


def inspect(data, hz):
    integer(hz, 1, 'rate in Hz', 1000)
    if not isinstance(data, dict) or data.get('type') != 'tileset':
        raise ValueError('expected an external JSON tileset, with type tileset')
    tiles = data.get('tiles', [])
    if not isinstance(tiles, list):
        raise ValueError('tiles must be an array')
    seen, out, remaining = set(), {}, LIMIT
    for tile in tiles:
        if not isinstance(tile, dict):
            raise ValueError('tile must be an object')
        key = integer(tile.get('id'), 0, 'local tile ID')
        if key in seen:
            raise ValueError(f'duplicate tile ID {key}')
        seen.add(key)
        if 'animation' in tile:
            try:
                r = plan(tile['animation'], hz, remaining)
            except ValueError as e:
                raise ValueError(f'tile {key}: {e}') from e
            out[key] = r
            remaining -= r['cycles'] * len(r['tile_ids'])
    return out


def unique(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError('duplicate JSON key ' + ascii(k))
        obj[k] = v
    return obj


def invalid_number(value):
    raise ValueError('unexpected JSON number ' + value)


def show(results, hz):
    print(f'Tile Tempo | {hz} Hz | animations found: {len(results)}')
    if not results:
        print('No tile animations found.')
    for key, r in results.items():
        print(f"\nTile {key} | {sum(r['durations_ms'])} ms per loop")
        print(f"  Rounding each frame separately: {r['individual_rounding_drift_ms']:+.6f} ms per loop")
        print(f"  Repeat the schedule ({r['cycles']} loops): {r['total_ticks']} ticks")
        print(f"  Largest timing error at a frame boundary: {r['max_error_ms']:.6f} ms")
        if r['zero_holds']:
            print(f"  WARNING: {r['zero_holds']} zero-tick holds. Review before use.")
            for i, count in enumerate(r['zero_count_by_frame']):
                if count:
                    print(f"    Frame {i+1} (tile {r['tile_ids'][i]}) skipped in {count}/{r['cycles']} loops")
        else:
            print('  Every frame gets at least one tick.')
        print('  Local IDs in frame order:', *r['tile_ids'])
        for i, row in enumerate(r['holds'], 1):
            print(f'  Loop {i:>4} |', *row)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('tsj', type=Path, nargs='?', help='external Tiled JSON tileset')
    source.add_argument('--demo', action='store_true', help='use the two-frame example')
    parser.add_argument('--hz', type=int, default=60, help='integer simulation ticks per second (default 60)')
    parser.add_argument('--json', action='store_true', help='emit the full schedule as JSON')
    args = parser.parse_args()
    try:
        data = DEMO
        if not args.demo:
            with args.tsj.open('rb') as stream:
                raw = stream.read(8 * 1024 * 1024 + 1)
            if len(raw) > 8 * 1024 * 1024:
                raise ValueError('file exceeds 8 MiB')
            data = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique, parse_constant=invalid_number)
        results = inspect(data, args.hz)
    except (ValueError, OSError, RecursionError) as e:
        parser.error(str(e))
    if args.json:
        print(json.dumps(dict(hz=args.hz, animations=results)))
    else:
        show(results, args.hz)


if __name__ == '__main__':
    main()
