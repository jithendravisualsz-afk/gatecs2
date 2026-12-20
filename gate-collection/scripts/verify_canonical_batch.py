"""Regenerate counts directly from canonical JSON and test GATEOS scoring support."""
import json
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / 'metadata'
REPORT = ROOT / 'reports'


def verify():
    canonical_path = META / 'canonical-2022-2026.json'
    records = json.loads(canonical_path.read_text(encoding='utf-8'))

    by_year_session = {}
    type_counts = Counter()
    quarantine_counts = Counter()
    subject_counts = Counter()
    unsupported_cases = []
    supported_records = []

    for r in records:
        key = f"{r['year']}-{r['session']}"
        grp = by_year_session.setdefault(key, {
            'year': r['year'], 'session': r['session'], 'total': 0,
            'marks': 0, 'reconciled': 0, 'quarantined': 0,
            'MCQ': 0, 'MSQ': 0, 'NAT': 0,
        })
        grp['total'] += 1
        grp['marks'] += r['marks']
        grp[r['type']] += 1
        type_counts[r['type']] += 1

        if r['verification']['quarantined']:
            grp['quarantined'] += 1
            quarantine_counts['quarantined'] += 1
        else:
            grp['reconciled'] += 1
            quarantine_counts['reconciled_non_quarantined'] += 1

        subject_counts[r['subjectId'] or 'unassigned_null'] += 1

        kind = r['official']['answerRule']['kind']
        alts = r['official']['answerRule'].get('alternatives', [])
        ranges = r['official']['answerRule'].get('ranges', [])
        is_unsupported = (
            kind in ('marks_to_all', 'withdrawn', 'manual_review')
            or (kind == 'accepted_choices' and len(alts) > 1)
            or (kind == 'accepted_ranges' and len(ranges) > 1)
        )
        if is_unsupported:
            unsupported_cases.append({
                'id': r['id'],
                'type': r['type'],
                'marks': r['marks'],
                'officialKeyRaw': r['official']['officialKeyRaw'],
                'answerRuleKind': kind,
                'reason': (
                    'MTA/withdrawn not evaluated by evaluateQuestionResponse'
                    if kind in ('marks_to_all', 'withdrawn', 'manual_review')
                    else 'gateScoring.js supports only single answer array or single min/max range, not multiple OR alternatives'
                ),
            })
        else:
            supported_records.append(r)

    node_code = """
import fs from 'fs';
import { evaluateQuestionResponse, formatCorrectAnswer } from './GATECS/src/utils/gateScoring.js';
const qs = JSON.parse(fs.readFileSync(0, 'utf8'));
let passed = 0;
for (const q of qs) {
  const ev = evaluateQuestionResponse(q, q.type === 'NAT' ? String(q.correctAnswer) : q.correctAnswer);
  if (!ev.isCorrect || ev.score !== q.marks) throw new Error('Scoring failed for ' + q.id);
  if (!formatCorrectAnswer(q)) throw new Error('Format failed for ' + q.id);
  if (q.type === 'NAT') {
    if (!evaluateQuestionResponse(q, String(q.minAnswer)).isCorrect) throw new Error('min bound fail ' + q.id);
    if (!evaluateQuestionResponse(q, String(q.maxAnswer)).isCorrect) throw new Error('max bound fail ' + q.id);
    if (evaluateQuestionResponse(q, String(q.minAnswer - 0.01)).isCorrect) throw new Error('below min pass ' + q.id);
    if (evaluateQuestionResponse(q, String(q.maxAnswer + 0.01)).isCorrect) throw new Error('above max pass ' + q.id);
  } else if (q.type === 'MCQ') {
    const wrong = ['A','B','C','D'].find(c => c !== q.correctAnswer);
    const wev = evaluateQuestionResponse(q, wrong);
    if (wev.isCorrect || Math.abs(wev.score + q.marks / 3) > 1e-9) throw new Error('MCQ negative fail ' + q.id);
  } else if (q.type === 'MSQ') {
    const wrong = ['A','B','C','D'].filter(c => !q.correctAnswer.includes(c));
    const wev = evaluateQuestionResponse(q, wrong.length ? [wrong[0]] : []);
    if (wrong.length && (wev.isCorrect || wev.score !== 0)) throw new Error('MSQ zero-mark fail ' + q.id);
  }
  passed++;
}
console.log(JSON.stringify({ passed }));
"""
    res = subprocess.run(
        ['node', '--input-type=module', '-e', node_code],
        cwd=ROOT.parent,
        input=json.dumps(supported_records),
        capture_output=True,
        text=True,
        check=True,
    )
    node_out = json.loads(res.stdout)

    summary = {
        'sourceCanonicalFile': 'metadata/canonical-2022-2026.json',
        'totalRecords': len(records),
        'uniqueIds': len({r['id'] for r in records}),
        'typeCounts': dict(type_counts),
        'statusCounts': dict(quarantine_counts),
        'subjectCounts': dict(subject_counts.most_common()),
        'yearSessionCounts': list(by_year_session.values()),
        'scoringValidation': {
            'totalRecords': len(records),
            'supportedAndPassed': node_out['passed'],
            'unsupportedScoringCasesCount': len(unsupported_cases),
            'unsupportedScoringCases': unsupported_cases,
        },
    }
    out = REPORT / 'canonical-scoring-summary.json'
    out.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    verify()
