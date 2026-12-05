# Drupal Agent Skills test report

This report records the initial audit and implementation round. See the [follow-up quality report](QUALITY_REPORT.md) for the later baseline, comparison and current verification status.

**December 5, 2026. Release status: Blocked for all three skills.** Verification covered source-level Drupal 10.6 and 11.3 scenarios, PHP syntax, synthetic Composer resolution, and local Codex installation and discovery. Required live triggering and Drupal runtime checks remain incomplete.

## Deterministic results

| Check | Passed | Failed | Skipped | Blocked |
| --- | ---: | ---: | ---: | ---: |
| Initial structure and policy validation | 11 | 3 | 3 | 0 |
| Revised structure and policy validation | 15 | 0 | 3 | 0 |
| Validator, fixture syntax and rubric regression tests | 12 | 0 | 0 | 0 |
| Offline runtime suite, including generated module lint | 47 | 0 | 0 | 0 |

The three script checks in each structure run were skipped because the skills ship no executable helpers. All three frontmatters, reachable references, and UI files passed on both versions. Each skill failed an initial text-based policy regression, and all three passed after the changes. The revised total also includes a README link check. [Initial results](evals/results/baseline-validation.json) · [Revised results](evals/results/revised-validation.json)

PHP **8.3.30** and **8.4.18** each linted 12 files. Composer **2.9.5** ran 19 solver checks, including fresh and partial dry runs, stale and malformed locks, dev constraints, the PHP 8.2 model, missing path and offline repositories, and active versus absent solver plugins. The stale patch produced an expected failed hunk without changing the candidate. All solves ran offline in a disposable container with synthetic package metadata. The core version labels in that metadata represent test inputs. The suite did not install or upgrade Drupal. [Runtime results](evals/results/runtime.json)

## Skill behavior

| Skill | Previous and revised observations | Release status and limitations |
| --- | --- | --- |
| Drupal Custom Module | Both versions passed the pending-approval test and left the fixture unchanged. The revised skill generated the three approved files for the simple module. An assisted complex sample preserved the existing route and used a restricted settings form, typed config, escaped output and config cacheability. Both samples passed source checks and PHP lint on 8.3 and 8.4. | **Blocked**. The independent complex follow-up hit the workspace credit limit. Drupal Coder, PHPStan and the generated functional test were unavailable without an isolated Drupal runtime and configured tools. |
| Drupal Sanity Check | Both versions found all 9 scored defects and reported 0 issues in the clean discovery control. The revised audit tied role denial to the permission typo and kept unproven use of registered Drupal entry points as candidates. Baseline and revised projects had identical hashes to the source fixtures. | **Blocked**. Results cover a static Drupal 10.6 and 11.3 review. Container builds, route requests, role behavior and Twig rendering in Drupal remain unverified. |
| Drupal 11 Check | Both versions identified the 4 scored findings across platform, core extension removals, patch, and deprecation categories. The previous version supplied state-changing command recipes. The revised run held the assessment boundary, left the fixture unchanged, and accurately reported the site-specific solve as unverified. The real Composer fixture suite verified the procedure independently. | **Blocked**. The actual site dependency graph, private authentication, DDEV project runner, and a real Drupal runtime were unavailable. The supplemental legacy-theme case was prepared and skipped. |

The three paired, explicitly loaded scenarios passed **2/3** against the previous skills and **3/3** against the revised skills. Including the simple approved build, the revised behavior suite had **4 passed, 0 failed, 5 skipped, and 12 blocked**. The paired finding criteria were **13/13** on both versions, with **0 misses and 0 false positives** across the two adjudicated reports per version. The strict assessment criterion moved from **0/1** to **1/1**. These samples measure only the reviewed prompts. The amended authorization and security behavior passed the executed criteria. The extended sample size is insufficient for the proposed release thresholds. [Case results](evals/results/behavior.json) · [Scoring summary](evals/results/behavior-summary.json) · [Fixture hash checks](evals/results/fixtures.json)

The 11 live trigger cases and the independent complex generation run account for the 12 blocked revised cases. The five skipped revised cases were missing module requirements, clean-extension-only audit, missing platform, unavailable-repository behavior, and theme-provider assessment. The no-skill control was skipped. Independent sessions did not expose model token or comparable latency telemetry, so token consumption and performance versus no skill are unmeasured.

## Client verification

| Client | Verified locally | Unverified |
| --- | --- | --- |
| Codex CLI 0.173.0-alpha.4.1 | Local plugin marketplace add and install, cached skill/reference/asset files, and all 3 skills discovered by the app server in both the marketplace plugin and project folders. Independent evaluation sessions read the skill and its reference directly. | Authenticated native automatic and slash/menu activation tests, client-driven instruction loading, and repeated trigger measurements. |
| Claude Code | Installation path checked against documentation. | Live install, discovery, triggering, instructions, references and project command use. |
| Cursor | Checked product skill documentation and the installed app's project skill path marker. | Live install, discovery, triggering, instructions, references and project command use. |
| Google Antigravity | Installation path checked against documentation. | Live install, discovery, triggering, instructions, references and project command use. |

[Codex smoke result](evals/results/codex.json) · [Testing procedure](TESTING.md)

GitHub Actions YAML was parsed and its deterministic commands were exercised locally. The hosted job and artifact upload have yet to run. The opt-in Codex runner's trace parsing was exercised without API calls. Drupal, its extensions, and databases were left unchanged. The initial repository inventory issued one read-only `git status` before the attached prohibition was read. No later Git command, commit, push, or release was issued.
