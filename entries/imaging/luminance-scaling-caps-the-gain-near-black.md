---
{
  "id": "luminance-scaling-caps-the-gain-near-black",
  "kind": "lesson",
  "tier": "organisation",
  "status": "accepted",
  "summary": "Never scale colour by wanted/luminance without capping the gain: near-black pixels turn into saturated blobs; cap it and add the rest as grey",
  "when": {
    "paths": [
      "**/*Light*.kt",
      "**/*Shadow*.kt",
      "**/*Tone*.kt"
    ],
    "tasks": [
      "lift shadows",
      "scale colour to a wanted luminance",
      "fix a colour cast in a tone step"
    ]
  },
  "author": "dreaming",
  "sources": [
    {
      "note": "knowledge-store (Photo-Edit-Toolbox), report 2026-12-03-4, organisation candidate; repository episode shadow-lift-scaled-near-black-into-blue-cast"
    }
  ],
  "evidence": {
    "repos": 1,
    "occurrences": 1,
    "first": "2026-12-03",
    "last": "2026-12-03"
  },
  "scope": [
    "imaging"
  ]
}
---
**Never** reach a wanted luminance by multiplying linear RGB by wanted / y with no cap, because for a near-black pixel such as (0, 0, 1) y is tiny, the factor runs into the thousands and the one non-zero channel saturates into a coloured blob. Instead cap the gain with a bound that stays continuous in y (so no banding appears), add what the capped gain cannot reach as grey so the output luminance is still exactly the wanted one, and test that near-black pixels lift without changing hue.
