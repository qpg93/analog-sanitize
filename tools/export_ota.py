"""Export one verified, recorded OTA point for the portable measurement checker."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

from tools import replay_ota as ota

# Conservative absolute rounding bounds for this fixture's printed outputs only.
ERROR = {'gain_db': '0.00005', 'crossover_hz': '50', 'phase_margin_deg': '0.00005', 'power_uw': '0.00005'}
UNITS = {'gain_db': 'dB', 'crossover_hz': 'Hz', 'phase_margin_deg': 'deg', 'power_uw': 'uW'}


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def proposal_id(controls, proposal):
    return digest(json.dumps([controls, proposal], sort_keys=True, allow_nan=False))


def packet(controls, proposal, point, source, simulation_id):
    """For the owner-side teaching adapter only, after establishing the point's origin."""
    ota.bind(controls, proposal)
    ota.margins(point)
    contract = ota.measurements.load_contract(ota.OTA / 'source/limits.json')
    record = {
        'format': 'evidence-1',
        'design_id': digest(ota.load('source/circuit.sp')),
        'proposal_id': proposal_id(controls, proposal),
        'fixture_id': digest(ota.load('source/testbench.sp')),
        'model_id': digest(source),  # Model cards are also part of the design digest.
        'simulations': {'nominal': simulation_id},
        'absolute_error': dict(ERROR),
    }
    stream = io.StringIO(newline='')
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(ota.measurements.BOUND_HEADER)
    for metric, unit in UNITS.items():
        writer.writerow([record['design_id'], record['proposal_id'], simulation_id,
                         'nominal', metric, unit, 'ok', point[metric]])
    payload = stream.getvalue().encode()
    record['binding'] = ota.measurements.evidence_binding(contract, record, payload)
    return payload, record


def recorded(name):
    controls = ota.record('review/controls.json')
    proposal = ota.record('review/proposals.json')[name]
    records = ota.record('source/characterization.json')
    point, source = records[name], records['source']
    origin = ota.evidence_id(controls, proposal, point, source, 'nominal')
    if records['condition'] != 'nominal' or origin != records['evidence'][name]:
        raise ValueError('stale characterization')
    return packet(controls, proposal, point, source, origin)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('round', choices=ota.ROUNDS)
    parser.add_argument('output', type=Path, help='new private directory outside the checkout')
    args = parser.parse_args()
    try:
        if args.output.resolve().is_relative_to(ota.OTA.parents[1]):
            raise ValueError('do not export into the checkout')
        payload, record = recorded(args.round)
        args.output.mkdir(mode=0o700, exist_ok=False)
        (args.output / 'readings.csv').write_bytes(payload)
        (args.output / 'evidence.json').write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    except (OSError, ValueError, KeyError, TypeError):
        parser.error('check fixture evidence and use a new private output directory')


if __name__ == '__main__':
    main()
