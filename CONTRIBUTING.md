# Contributing to dumbDJ

Thanks for helping.

## License of contributions

dumbDJ is released under the GNU General Public License v3.0 or later. By sending a contribution (a pull request, a patch or code in an issue), you agree that it is released under the same license.

## Source file notice

Every source file starts with the GPL notice. Copy it from any existing file, in that language's comment style, and keep the copyright line as it is. Add your own copyright line below it if you made a substantial change.

Config files that can't hold comments (such as `package.json`) don't need the notice.

## Before you send a change

- Run the backend tests: `cd backend && .venv/bin/python -m pytest`
- Build the web page: `cd frontend && npm run build`
- Don't add songs, loops or samples unless they are your own work or released as CC0, and say which in the pull request.
- Don't add a dependency without listing its license in `THIRD_PARTY_NOTICES.md`.
