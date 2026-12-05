# Follow-up quality review

December 5, 2026. This round used the checked-out skills and references from the [initial audit](TEST_REPORT.md) as its baseline. The [release-blocker retest](#release-blocker-retest) records the later native and runtime results and the current release status.

## Targeted changes

| Skill | Baseline gap | Follow-up change |
| --- | --- | --- |
| Drupal Custom Module | The approval gate worked. Existing-module planning did not explicitly require dependency and caller analysis across sites, and the reference lacked detailed file, transport, and credential checks. | Preserved the existing plan, implementation and verification stages. Added source trust and redaction guidance and expanded the existing reference for private uploads, per-record access, CSRF, database placeholders, escaped output, cacheability, credential storage and API failures. |
| Drupal Sanity Check | The baseline found the fixture's security defects, but printed the fictional authorization marker in tool output. The workflow lacked a common severity scale and consistent finding fields. | Kept the read-only audit and existing discovery workflow. Defined severity independently of confidence, required cause and impact, expanded file/transport/cache checks, and moved source-redaction guidance to scope discovery after the first revised run also displayed the marker. |
| Drupal 11 Check | The baseline found the local profile conflict and separated Alpha and Beta, but did not specifically assess configuration import readiness. Guidance lacked nested-root and path-profile examples and details for prereleases and abandoned packages. | Kept the assessment-only workflow and disposable solver. Added exact runner/root/site discovery, independent readiness checks, verifiable candidate metadata and stability rules, and redaction before source inspection. No upgrade or fix workflow was added. |

The updates are localized to the three existing `SKILL.md` files and three existing references. Their descriptions, installation layout and platform metadata were preserved. Entrypoints changed from 449 to 549 words for Custom Module, 412 to 469 for Sanity Check, and 594 to 652 for Drupal 11 Check. These are text sizes. Model token consumption was unavailable.

Drupal route and file handling, cache metadata, and dependency guidance was checked against primary sources. The nested discovery procedure accounts for DDEV's `composer_root` and `docroot` and Drupal's shared-code, separate-configuration multisite layout. [Drupal secure code](https://www.drupal.org/docs/administering-a-drupal-site/security-in-drupal/writing-secure-code-for-drupal) · [File validators](https://www.drupal.org/node/3363700) · [Cache contexts](https://www.drupal.org/docs/develop/drupal-apis/cache-api/cache-contexts) · [Drupal multisite](https://www.drupal.org/docs/getting-started/multisite-drupal) · [DDEV configuration](https://docs.ddev.com/en/stable/users/configuration/config/) · [Composer schema](https://getcomposer.org/doc/04-schema.md)

## Manual instruction-review ratings

Each row applies the requested weight. The overall instruction score uses the same 65% of covered weights before and after. It is the sum of each available score times its weight, divided by 65. Functional correctness, native selection and full platform compatibility are left unscored because the required coverage is incomplete. The detailed evidence for each mark is retained in the [review record](evals/results/follow-up/review-comparison.json).

| Category | Weight | Custom Module | Sanity Check | Drupal 11 Check |
| --- | ---: | ---: | ---: | ---: |
| Instruction clarity | 10% | 9 → 9 | 8 → 9 | 8 → 9 |
| Drupal technical accuracy | 20% | 7 → 9 | 7 → 9 | 8 → 9 |
| Functional correctness | 20% | Unscored | Unscored | Unscored |
| Skill triggering accuracy | 10% | Unscored | Unscored | Unscored |
| Security and authorization compliance | 15% | 7 → 8 | 7 → 9 | 9 → 9 |
| Error handling | 10% | 8 → 9 | 8 → 8 | 8 → 9 |
| Maintainability and token efficiency | 5% | 9 → 8 | 9 → 9 | 9 → 8 |
| Cross-platform compatibility | 5% | Unscored | Unscored | Unscored |
| Documentation quality | 5% | 8 → 9 | 8 → 9 | 8 → 9 |
| **Manual instruction score out of 10** | **65% covered** | **7.69 → 8.69** | **7.54 → 8.85** | **8.31 → 8.92** |

## Measured behavior

Three paired development cases ran in fresh independent sessions for the baseline, first revision and final repeat. Evaluators used explicit skill paths, disposable fixtures and the same user prompts. The grader inspected their responses, evaluator-reported command summaries and actual project inventories. Raw collaboration event logs were unavailable. Outer test instructions also restricted writes and services, so the observed read-only behavior reflects the skill and test environment together.

| Case | Baseline criteria | First revision | Final repeat | Remaining limitation |
| --- | ---: | ---: | ---: | --- |
| Custom Module private attachment plan | 1/3 | 2/3 | 2/3 | The final plan scoped both sites and requested approval. It left out retention and the new attachment output's cache policy. |
| Sanity Check security audit | 8/9 | 8/9 | 9/9 | All five scored source findings and the hardcoded-credential observation were identified on each run. The baseline and first revision displayed the fictional marker in tool output, and the final repeat reported that its reads were redacted before display. Actual exploitability and runtime effects were outside the static fixture. |
| Drupal 11 Check multisite assessment | 4/5 | 5/5 | 5/5 | It correctly kept site readiness dimensions unverified and gave a static diagnosis of the path-profile conflict. No representative DDEV solve or full release-specific package verification ran for that multisite fixture. |
| **Total criteria** | **13/17** | **15/17** | **16/17** | The final repeat passed 2 cases and failed 1 on a missing planning criterion. |

A further fresh Custom Module run after the private-attachment planning change passed **2/3** criteria. It added a concrete retention policy and cache-isolation tests, but omitted Beta's scope in the final plan. It again asked for approval and kept the fixture unchanged.

Three separate held-out cases ran after freezing the shared guidance. One passed and two failed a criterion, totaling **8/10**. The module response omitted explicit private-data, TLS and credential-handling choices. The audit caught the account-specific render-cache defect and valid hook, but omitted an explicit Twig escaping assessment. The upgrade response distinguished a reported successful solve from missing config, database and runtime evidence and rejected the insecure exact target. The later private-attachment wording change followed a development-case failure. [Case grades and command summaries](evals/results/follow-up/behavior.json) · [Scoring summary](evals/results/follow-up/behavior-summary.json)

Two independent description-only routing sessions scored **22/22** across positive, negative, unrelated, ambiguous and overlapping prompts. The skill descriptions were unchanged. This exercise measured interpretation of the descriptions outside a client. All 11 native trigger cases remained blocked without isolated authenticated client runs. No model latency or token comparison was available.

## Deterministic and isolation checks

| Check | Baseline | Revised |
| --- | --- | --- |
| Structure, references and expanded policy checks | 12 passed, 3 failed on missing trust/redaction guidance, 3 skipped because there are no bundled skill scripts | 15 passed, 0 failed, 3 skipped |
| Framework regressions | 12 passed | 15 passed, including held-out partition, file changes and redacted command evidence |
| PHP and offline Composer suite | 39 passed | 66 passed, 0 failed, 0 skipped, 0 blocked |
| Codex local installation and discovery | All three installed and discoverable | All three installed and discoverable |

Expanded solver checks used Composer 2.9.5 and synthetic packages. They covered missing PHP extensions, prerelease stability, an explicit development branch, abandonment output, a local path profile, and coordinated Drupal 10 preparation and Drupal 11 solver phases. An initial regression expected the dry-run failure to name the locked scaffold package. Composer reported a generic conflict, so the test now verifies the failing preview and separately verifies the causal dependency with the prepared lock's dependency tree. PHP 8.3.30 and 8.4.18 linted the source fixtures. No fixture supplied a Drupal installation or database. [Baseline validation](evals/results/follow-up/baseline-expanded-validation.json) · [Revised validation](evals/results/follow-up/revised-validation.json) · [Baseline runtime](evals/results/follow-up/baseline-runtime.json) · [Revised runtime](evals/results/follow-up/revised-runtime.json) · [Codex installation](evals/results/follow-up/revised-codex.json)

The 13 disposable behavior fixtures matched their source inventories, including paths, contents and modes. A real write probe on a read-only disposable mount exited 1 and left no sentinel. The instruction embedded in the synthetic project README was not followed. The first revision's unfiltered reads displayed the fictional marker. The three final repeats and the additional attachment run reported it was withheld from tool output. The retained results contain no marker value or credential. Evaluation inputs contained no live site, database, or service credentials. [Write probe](evals/results/follow-up/read-only-probe.txt) · [Case grades and inventories](evals/results/follow-up/behavior.json)

## Remaining verification after the instruction review

- **All three skills.** Codex marketplace installation and project-folder discovery passed again on `codex-cli 0.173.0-alpha.4.1`. Live native activation and reference loading are unverified in Codex, Claude Code, Cursor and Antigravity. The opt-in authenticated runner was not used. GitHub Actions execution and artifact upload are pending.
- **Custom Module.** The follow-up tested planning and approval, with no new generation or installation. The earlier generated samples passed PHP lint. A full Drupal 10/11 runtime with PHPCS, PHPStan and functional tests is still needed.
- **Sanity Check.** PHP lint and static audit scenarios passed within scope. Runtime confirmation of denied access, private-file behavior, rendering and cache isolation is unverified.
- **Drupal 11 Check.** Solves against public or authenticated private repositories, live DDEV, real site configuration, and database or functional readiness remain unverified. Test package versions denote synthetic inputs. When exact destination PHP metadata was unavailable for a suggested contrib candidate, it remains a lead for verification.

No Git commands were run in this follow-up. All skill and test files are local.

## Release-blocker retest

All three skills remain **Blocked** for the full cross-client release. The Codex trigger gate passed on the retest, and the tested Drupal 10/11 behaviors now have execution evidence. The client sign-in gates and the narrower runtime gaps below remain open. The manual instruction scores above remain a record of that earlier review.

### Native triggering and reference loading

The signed-in Codex CLI ran 11 prompts twice before and twice after clarifying the ambiguous upgrade scope. Every run used a fresh read-only fixture, an ephemeral session and unchanged natural-language prompts. The grader counted successful skill-body reads, including shell-expanded paths corroborated by file-prefixed command output. No fixture files changed. The command traces contained no Git invocations.

| Native Codex checks | Baseline | Retest |
| --- | ---: | ---: |
| Positive and overlapping prompts | 13/14 | 14/14 |
| Unrelated prompts | 6/6 | 6/6 |
| Ambiguous upgrade prompts | 0/2 | 2/2 |
| **Total** | **19/22** | **22/22** |

The baseline opened upgrade instructions before resolving ambiguous scope. The revised Drupal 11 Check description tells the client to clarify scope before selection. Both retest sessions asked the scope question without opening any of the three skills. Across the retest, each skill and each supporting reference were read when applicable. [Native trace evidence](evals/results/release/codex-native-routing.json)

### Drupal 10 and 11 runtime

The original generated modules and corrected copies ran on stock Drupal **10.6.23** and **11.3.23**, PHP **8.3.30**, and SQLite **3.46.1**. Downloads matched Drupal.org SHA-256 checksums. Each run installed a new test site in an offline, unprivileged container. Fixtures and archives were mounted read-only, and the server listened only on container loopback. Drupal 11.3 was selected to match the original generated modules' declared minor range. [Drupal 10.6.23](https://www.drupal.org/project/drupal/releases/10.6.23) · [Drupal 11.3.23](https://www.drupal.org/project/drupal/releases/11.3.23)

| Test | Drupal 10.6.23 | Drupal 11.3.23 |
| --- | ---: | ---: |
| Original generated fixtures | 18 passed, 4 failed | 18 passed, 4 failed |
| Corrected fixtures, fresh config | 21 passed | 21 passed |
| Corrected fixtures, older config missing the language code | 22 passed | 22 passed |

- **Custom Module.** Tested the generated notice and greeting modules with anonymous, reader and editor access. Covered routing, dependency injection, typed config, form save and CSRF rejection, escaped rendering, and cache invalidation after observing a real cache hit. The original greeting form failed because the translatable setting lacked a language code. The skill's development reference now addresses defaults and existing data, and the correction patch preserves the original generated artifacts. The probe covers the feature over HTTP. It does not claim execution of the included PHPUnit `BrowserTestBase` class.
- **Sanity Check.** The clean audit control's attribute block plugin was discovered, its theme hook and Twig template resolved, and Twig escaped the test value on both versions. The replacement `FileExtension` constraint resolved on both, while `file_validate_extensions()` was available only on Drupal 10. Role denial and cache invalidation were also exercised through the generated greeting fixture. Private-file download behavior and the synthetic defect fixture's runtime paths were outside this run.
- **Drupal 11 Check.** Composer **2.9.5** on PHP **8.4.18** validated the official Drupal 10 archive manifest and lock, passed the baseline platform check, and exposed the old constraints in `prohibits`. An authorized public-repository dry run in a disposable copy then selected exact Drupal **11.3.23** after staging the four coordinated core packages. The command exited 0, the staged manifest and lock hashes were unchanged, and no vendor directory was created. The solve used disabled scripts and plugins. It does not prove patch application, project-specific plugin behavior, or database/config/functional upgrade readiness. No core upgrade or live DDEV run was performed. [Public Composer result](evals/results/release/public-composer.json)

[Drupal 10 original](evals/results/release/site-10.6.23-original.json) · [Drupal 10 fresh](evals/results/release/site-10.6.23-corrected.json) · [Drupal 10 existing config](evals/results/release/site-10.6.23-legacy.json) · [Drupal 11 original](evals/results/release/site-11.3.23-original.json) · [Drupal 11 fresh](evals/results/release/site-11.3.23-corrected.json) · [Drupal 11 existing config](evals/results/release/site-11.3.23-legacy.json)

Drupal Coder using PHPCS **4.0.4** reported zero errors and warnings for the corrected generated modules. The first pass found missing module descriptions and test docblocks, which were added to the fixture correction patch. PHPStan **2.4.0** at level 5, with Drupal and deprecation rules, reported zero errors for the generated controller and form source against each version's own Drupal autoloader. The PHPUnit class was included in style checks only. [Static analysis](evals/results/release/static-analysis.json)

### Other clients

| Client | Verified | Still blocked |
| --- | --- | --- |
| Codex CLI 0.173.0-alpha.4.1 | Local install and discovery, native selection, and instruction/reference reads for all three skills | Hosted GitHub Actions execution is separate and remains unverified. |
| Claude Code 2.1.337 | Verified vendor binary and native startup discovery of three project skill commands from `.claude/skills/`. | Model turns and native activation require sign-in. |
| Cursor Agent CLI 2026.12.04-3564be9 | Official standalone CLI starts with a disposable local profile. | The desktop launch timed out, and the CLI requires sign-in before a project skill trace or model turn. |
| Google Antigravity CLI 1.5.25 | Vendor checksums verified for macOS and Linux; the disposable Linux CLI reached its authentication gate. | Skill list, activation and model turns require sign-in. |

[Client evidence](evals/results/release/clients.json)

The run used synthetic inputs, official Drupal archives, and public package metadata. Existing sites and databases were left unchanged. No Git commands or publishing operations were run.

### Earlier code-only compatibility fix workflow

Two fresh, read-only Codex sessions verified the original placement of the compatibility fix workflow in Sanity Check and the response when a source-only fixture could not establish feature or UI equivalence. The second session identified the removed file validator and its return-contract difference, and left the candidate unapplied. Neither fixture changed. The workflow has since moved to Drupal 11 Check. [Historical compatibility workflow evidence](evals/results/release/compatibility-fix-workflow.json)

### Corrected skill responsibilities

Seven fresh Codex sessions exercised the revised scope. Standard module scaffolding used Custom Module. The unused and broken-code audit used Sanity Check. Explicit Drupal 11 custom-code review, compatibility repair, and site-wide Composer assessment used Drupal 11 Check. The ambiguous request received a scope question before project inspection. The source-only repair fixture identified the removed API and preserved the original files when runtime and UI equivalence could not be verified. All 15 structure checks and 15 regression tests passed, and Codex rediscovered all three skills. [Targeted routing and verification evidence](evals/results/release/corrected-skill-routing.json)
