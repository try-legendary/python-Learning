# Help build PothBondhu

Start with [the planner](README.md). The first goal is one documented, independently checked journey toward NSU. The demonstration must remain usable without an account or internet connection.

## Choose a first contribution

| Task | What a finished contribution includes |
| --- | --- |
| Verify a service toward NSU | [Submit a route report](https://github.com/try-legendary/python-Learning/issues/new?template=pothbondhu-route.yml) with boarding and drop-off points, direction, operator, transfers, date and evidence. No coding required. |
| Improve keyboard and Bangla access | Translate the accessible labels for swap, road and condition. Check both languages using only the keyboard. Include the steps you tested. |
| Show a cost and time comparison | Compare each alternative with the fastest route in both languages. Test equal fares, equal times and a single available path. |
| Support one-way travel | Model directed connections separately from the sample two-way roads. Add a test where the outward journey works and the return needs a detour. |

## Send a change

1. [Search existing work](https://github.com/try-legendary/python-Learning/issues?q=PothBondhu) before starting. For a large change, open an issue describing the user problem and proposed behavior.
2. Fork the repository on GitHub. Clone your fork, create a branch with `git switch -c pothbondhu/my-change`, then enter `daily-practice/2026-12-21/PothBondhu`.
3. Run `sh check.sh` before and after editing. Use JDK 17 or newer and curl. For interface changes, also run `java -jar PothBondhu.jar` and check the page on a narrow screen in both languages.
4. Commit only relevant files. Push your branch to your fork and open a pull request against `try-legendary/python-Learning` on `main`. Include the problem, change, test output and any limitations. Add screenshots for interface changes without personal information.

## From evidence to real routes

Keep candidate reports in GitHub Issues. A maintainer should check a dated operator or public authority source, or compare independent observations, before marking a route verified. Check redistribution rights separately. Record direction, service hours, transfer points, fare basis and last verification date. Leave unknown values blank. Never infer a reverse service or convert the demonstration's estimates into real fares.

Before releasing real routing, separate sample and verified networks, show source and freshness for each service, and hide disputed or stale data pending review. The app currently does not import reports. Do not post passenger details, private phone numbers, exact personal travel histories, credentials or unredacted tickets.

The repository currently has no explicit open-source license. Public visibility alone does not grant broad reuse rights. Submit only work you have permission to contribute.
