# Changelog

## [0.16.0](https://github.com/andreoliwa/conjuring/compare/v0.15.0...v0.16.0) (2026-12-19)


### Features

* **ai:** add plan history and hide inactive OpenSpec dashboards ([bdfcecd](https://github.com/andreoliwa/conjuring/commit/bdfcecd870231988b5f3e08ee63946a8c978cca4))
* **ai:** simplify plan trees and use the OpenSpec dashboard ([79fd827](https://github.com/andreoliwa/conjuring/commit/79fd827313eaa9ed8fa577f0adcb22273c9e6a92))
* **media:** batch subtitle sync with preview ([6b4c762](https://github.com/andreoliwa/conjuring/commit/6b4c762fe81a23ce2e4a4c0d29e35bfa1dffb7ca))
* **media:** skip recently synced subtitles and show live sync progress ([ca4f4f0](https://github.com/andreoliwa/conjuring/commit/ca4f4f05d8d24cabe7b161b130a666ccc462b28d))


### Bug Fixes

* **ai:** always show OpenSpec dashboard ([d49b4e7](https://github.com/andreoliwa/conjuring/commit/d49b4e70fed51899801a01e55f0c883813fdab2a))
* **ai:** brighten canceled plan statuses ([0a8ffec](https://github.com/andreoliwa/conjuring/commit/0a8ffec012f2e9a746582e47c4827feeaffaf2fe))
* **ai:** load plan ignore settings on Python 3.10 ([8bcc7cc](https://github.com/andreoliwa/conjuring/commit/8bcc7cc360eb1596c133dcb98a0bb309a79cc5c7))


### Documentation

* **spellbook:** use current conjure methods in import examples ([d085146](https://github.com/andreoliwa/conjuring/commit/d0851469ae2becf9dd23163d5329c2664b34e424))

## [0.15.0](https://github.com/andreoliwa/conjuring/compare/v0.14.0...v0.15.0) (2026-10-18)

### Features

- **ai:** allow committing planning files during setup ([741e867](https://github.com/andreoliwa/conjuring/commit/741e8676b14e444d556ca06901799cd8f994869e))
- **ai:** clean unpushed LLM co-authors ([83d945d](https://github.com/andreoliwa/conjuring/commit/83d945de9d311ef4bf9b8877306c0c2d5f0f32f4))
- **ai:** list valid plan statuses ([b9ce934](https://github.com/andreoliwa/conjuring/commit/b9ce934baf2c94e38b22e948694faae05b865c6c))
- **ai:** set up OpenSpec skills and local ignores ([d9dcfed](https://github.com/andreoliwa/conjuring/commit/d9dcfed9924cff93d493d2d5cb3cf68c679d7904))
- **ai:** show cleaned commit subjects ([db87555](https://github.com/andreoliwa/conjuring/commit/db87555f44e07db70af7e7ee4739a662ab0d3a00))
- **ai:** show OpenSpec change progress in plans ([caca9a0](https://github.com/andreoliwa/conjuring/commit/caca9a077cac4d0d2b6a751b9c791b66c1abe21e))
- **duplicity:** stream backup activity ([f8f0b21](https://github.com/andreoliwa/conjuring/commit/f8f0b2180467c49d59a66dd51991861e3a4ffb12))
- **git:** exclude explicit paths without prompting ([10c0ee4](https://github.com/andreoliwa/conjuring/commit/10c0ee481c7fe75ae40268f41ac2f2eb15831001))

### Bug Fixes

- **ai:** hide closed GSD work ([7700b1a](https://github.com/andreoliwa/conjuring/commit/7700b1a614ae5f2780b1312340b4d68acfac1889))
- **ai:** keep plan paths readable in narrow panes ([b988c95](https://github.com/andreoliwa/conjuring/commit/b988c95e30517b5412468987b28aa97992cc0c00))
- **ai:** preserve terminal access during OpenSpec setup ([e9efe00](https://github.com/andreoliwa/conjuring/commit/e9efe00a38f850587f03ded946fcb6c0fe5b81cc))
- **ai:** retain quick task directory names ([c145dc3](https://github.com/andreoliwa/conjuring/commit/c145dc3f9d623b3453540788e4b31fe65aefe0a6))
- **cli:** compare init files without home or stdin access ([db38778](https://github.com/andreoliwa/conjuring/commit/db3877848681a270f2c2da1e1738b5e7ba04867c))
- **cli:** replace bundled fzf dependency ([8f697db](https://github.com/andreoliwa/conjuring/commit/8f697db795093d4cca16b55dadc6730fc22a9a40))
- **git:** use real TTY for log pager ([f51da1b](https://github.com/andreoliwa/conjuring/commit/f51da1bf0439f092dbd8bc0559e0155d0354882d))
- **media:** delete empty trees across multiple roots ([a0bf0b9](https://github.com/andreoliwa/conjuring/commit/a0bf0b94e87e48d527dbfc7bfaa0bcd125884451))

## [0.14.0](https://github.com/andreoliwa/conjuring/compare/v0.13.1...v0.14.0) (2026-08-19)

### Features

- **grimoire:** support external task binaries ([2e51ae5](https://github.com/andreoliwa/conjuring/commit/2e51ae555d18a185229455dbbb29daded86327b8))
- **media:** add video subtitle transcription ([a9ce011](https://github.com/andreoliwa/conjuring/commit/a9ce011ea31b9974e0e75f23215fdc6c2e5719ab))

### Bug Fixes

- **git:** sort dirty repository output ([06310ef](https://github.com/andreoliwa/conjuring/commit/06310ef573fa763b1766ab535300d5e1ffb67291))

## [0.13.1](https://github.com/andreoliwa/conjuring/compare/v0.13.0...v0.13.1) (2026-07-26)

### Bug Fixes

- **shell:** refresh completions at startup ([8c595b3](https://github.com/andreoliwa/conjuring/commit/8c595b39482dde22705013623bc17ce16fed6e38))

## [0.13.0](https://github.com/andreoliwa/conjuring/compare/v0.12.0...v0.13.0) (2026-07-11)

### Features

- **ai:** display table with GSD plan docs ([dee748a](https://github.com/andreoliwa/conjuring/commit/dee748a3b4c1648f500a2e8a4fd2a766fe3b7ebc))
- **ai:** fall back to PLAN frontmatter for quick task status ([3b90db5](https://github.com/andreoliwa/conjuring/commit/3b90db5e668650e1184594a07a08aa3ebc94b977))
- **ai:** show quick tasks alongside GSD phases in plans table ([e51461b](https://github.com/andreoliwa/conjuring/commit/e51461b7f052a1ac9cbf69b2c840d92b8d4dd4a1))
- **conjuring:** re-export Binary, ConjuringTask, task from package **init** ([1357268](https://github.com/andreoliwa/conjuring/commit/135726844e8416114bfec3c5da17838106ac6246))
- **git:** add oneline flag to log_since task ([e1619f0](https://github.com/andreoliwa/conjuring/commit/e1619f0573059a0d6148a4a3bf8bf2677d257219))
- **git:** add requires check and rename dir_ to subdir in git.import-repos ([eb3db20](https://github.com/andreoliwa/conjuring/commit/eb3db2002d670f8f3b6e9539197f510a40ff4aea))
- **git:** add two-path next steps to git.extract-subtree ([a49de2d](https://github.com/andreoliwa/conjuring/commit/a49de2deef51e98abd75e741cd80a69c6b5f5fcd))
- **git:** warn instead of block on default branch ([b46d9fe](https://github.com/andreoliwa/conjuring/commit/b46d9fe9e54412176f794e98c4493a0e47b9d661))
- **grimoire:** add Binary enum for required external CLI binaries ([c1b3f86](https://github.com/andreoliwa/conjuring/commit/c1b3f86be06cc7667818af17df6dea509497fc1f))
- **grimoire:** add ConjuringTask subclass and task wrapper with requires checking ([d430c50](https://github.com/andreoliwa/conjuring/commit/d430c50689739760b8ca1ffb1b8f7bf7df26d476))
- **grimoire:** add default parameter to ask_yes_no ([d5f6269](https://github.com/andreoliwa/conjuring/commit/d5f62699cba70a163e799610351dd01d1a672149))
- **grimoire:** add GIT_FILTER_REPO to Binary enum ([2baf806](https://github.com/andreoliwa/conjuring/commit/2baf8062834699f521913deeef49ef1486165269))
- **shell:** add kill_process task to stop processes by path or cmdline fragment ([4ff17e7](https://github.com/andreoliwa/conjuring/commit/4ff17e70cee80162ff2311b91fc35aabcbfb9736))

### Bug Fixes

- **deps:** declare click as explicit dependency ([61833ed](https://github.com/andreoliwa/conjuring/commit/61833edad39cbb91549d90d371279ea38fb78e18))
- **git:** replace git-extras default branch detection with origin/main check ([8ac23fe](https://github.com/andreoliwa/conjuring/commit/8ac23fecf547e02ab596e32dd446ee5a24222e00))
- **git:** use run_command(interactive=True) in git.rewrite ([4657fd3](https://github.com/andreoliwa/conjuring/commit/4657fd384e450aab57bd2a6cee5b02a17d83558b))
- **grimoire:** run fzf interactively via direct subprocess ([4384d71](https://github.com/andreoliwa/conjuring/commit/4384d71e05b31bbe50c433ffde7f445e4a0a021c))
- **media:** convert HEIC via sips, fix copy on exFAT, return Path from shrink_and_copy ([5d259d9](https://github.com/andreoliwa/conjuring/commit/5d259d94bcbe6ca8317c76551e37c31593e2c871))

### Documentation

- create LICENSE ([032ab0a](https://github.com/andreoliwa/conjuring/commit/032ab0a32ff374ba4fb8ac8a8ab880a94a3e8da8))

## [0.12.0](https://github.com/andreoliwa/conjuring/compare/v0.11.0...v0.12.0) (2026-05-24)

### Features

- **duplicity:** add --allow-source-mismatch flag to backup task ([788d052](https://github.com/andreoliwa/conjuring/commit/788d052a7100e5d52fb7772ec53084aac107175a))
- **duplicity:** display --archived and --planned files ([8c78d8c](https://github.com/andreoliwa/conjuring/commit/8c78d8cde784c10f2f094f6e70e3f563af64205a))
- **duplicity:** generate work-dir include patterns dynamically from repo_root ([d1354be](https://github.com/andreoliwa/conjuring/commit/d1354bed04b3ec2d707a44f8c8d7df8e32f147bf))
- **duplicity:** rename ls-files to ls, add --host param ([a13bfb6](https://github.com/andreoliwa/conjuring/commit/a13bfb6dfb35a17485a6e192d4f1c91bd12c8cfe))
- **shell:** add hostname-set task with auto-generated opaque name ([2e8ab4f](https://github.com/andreoliwa/conjuring/commit/2e8ab4f7c36f60637024aef1e8d6a00404db72dd))

### Bug Fixes

- **grimoire:** get_hostname strips full domain, not just .local ([69af1e4](https://github.com/andreoliwa/conjuring/commit/69af1e4561571bc3479df7c9fb98c4eccd7845bd))
- **grimoire:** use shell=True in run_command interactive mode to support pipes ([40f7e16](https://github.com/andreoliwa/conjuring/commit/40f7e161144baee19ef67669db5bb88214d3829b))

## 0.11.0 (2026-05-09)

**Full Changelog**: https://github.com/andreoliwa/conjuring/compare/v0.10.0...v0.11.0

## 0.10.0 (2026-05-09)

## What's Changed

- chore(deps): update pre-commit hook commitizen-tools/commitizen to v4.15.0 by @renovate[bot] in https://github.com/andreoliwa/conjuring/pull/68
- chore(deps): update actions/checkout action to v6 by @renovate[bot] in https://github.com/andreoliwa/conjuring/pull/69
- ci(pre-commit): autoupdate by @pre-commit-ci[bot] in https://github.com/andreoliwa/conjuring/pull/67

**Full Changelog**: https://github.com/andreoliwa/conjuring/compare/v0.9.0...v0.10.0

## 0.9.0 (2026-05-02)

## What's Changed

- build(deps): bump urllib3 from 2.3.0 to 2.6.3 by @dependabot[bot] in https://github.com/andreoliwa/conjuring/pull/59
- build(deps): bump pygments from 2.19.1 to 2.20.0 by @dependabot[bot] in https://github.com/andreoliwa/conjuring/pull/62
- build(deps): bump requests from 2.32.3 to 2.32.5 by @dependabot[bot] in https://github.com/andreoliwa/conjuring/pull/61
- [pre-commit.ci] pre-commit autoupdate by @pre-commit-ci[bot] in https://github.com/andreoliwa/conjuring/pull/54

**Full Changelog**: https://github.com/andreoliwa/conjuring/compare/v0.8.0...v0.9.0

## 0.8.0 (2026-05-02)

## What's Changed

- [pre-commit.ci] pre-commit autoupdate by @pre-commit-ci[bot] in <https://github.com/andreoliwa/conjuring/pull/12>
- chore(deps): update pre-commit hook igorshubovych/markdownlint-cli to v0.35.0 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/14>
- chore(deps): update pre-commit hook pre-commit/mirrors-mypy to v1.4.0 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/15>
- fix(deps): update dependency ruamel-yaml to v0.17.32 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/16>
- chore(deps): update pre-commit hook pre-commit/mirrors-prettier to v3.0.1 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/17>
- build(deps): bump urllib3 from 1.26.14 to 1.26.17 by @dependabot[bot] in <https://github.com/andreoliwa/conjuring/pull/18>
- build(deps): bump certifi from 2022.12.7 to 2023.7.22 by @dependabot[bot] in <https://github.com/andreoliwa/conjuring/pull/19>
- chore(deps): update dependency pytest to v7.4.4 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/21>
- chore(deps): update dependency ipython to v8.23.0 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/22>
- ci: upgrade peaceiris/actions-gh-pages@v4 by @andreoliwa in <https://github.com/andreoliwa/conjuring/pull/24>
- [pre-commit.ci] pre-commit autoupdate by @pre-commit-ci[bot] in <https://github.com/andreoliwa/conjuring/pull/13>
- build(deps): bump idna from 3.4 to 3.7 by @dependabot[bot] in <https://github.com/andreoliwa/conjuring/pull/23>
- chore(deps): update dependency pytest-mock to v3.14.0 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/29>
- fix(deps): update dependency ruamel-yaml to v0.18.6 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/26>
- fix(deps): update dependency tomlkit to v0.12.4 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/27>
- chore(deps): update dependency pytest to v8.1.1 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/28>
- chore(deps): update pre-commit hook astral-sh/ruff-pre-commit to v0.6.4 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/35>
- fix(deps): update dependency requests to v2.32.2 [security] by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/36>
- fix(deps): update dependency tqdm to v4.67.1 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/37>
- chore(deps): update softprops/action-gh-release action to v2 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/45>
- chore(deps): update actions/setup-python action to v6 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/49>
- chore(deps): update actions/checkout action to v5 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/47>
- feat(git): display dirty repos on a rich table by @andreoliwa in <https://github.com/andreoliwa/conjuring/pull/55>
- chore(deps): update pre-commit hook psf/black-pre-commit-mirror to v25.12.0 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/56>
- chore(deps): update pre-commit hook pre-commit/mirrors-mypy to v1.19.1 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/57>
- chore(deps): update pre-commit hook astral-sh/ruff-pre-commit to v0.15.6 by @renovate[bot] in <https://github.com/andreoliwa/conjuring/pull/60>

## New Contributors

- @pre-commit-ci[bot] made their first contribution in <https://github.com/andreoliwa/conjuring/pull/12>

**Full Changelog**: <https://github.com/andreoliwa/conjuring/compare/v0.7.0...v0.8.0>
