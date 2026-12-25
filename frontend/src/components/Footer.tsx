/*
 * dumbDJ
 * Copyright (C) 2026 HrishiMohite
 *
 * This program is free software: you can redistribute it and/or modify it
 * under the terms of the GNU General Public License as published by the
 * Free Software Foundation, either version 3 of the License, or (at your
 * option) any later version.
 *
 * This program is distributed in the hope that it will be useful, but
 * WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General
 * Public License for more details.
 *
 * You should have received a copy of the GNU General Public License along
 * with this program. If not, see <https://www.gnu.org/licenses/>.
 */

export default function Footer() {
  return (
    <footer className="footer">
      Made by HrishiMohite ·{" "}
      <a
        href="https://www.gnu.org/licenses/gpl-3.0.html"
        target="_blank"
        rel="noreferrer"
      >
        GPL-3.0
      </a>
      {" · "}
      <a
        href="https://github.com/HrishiiMohite/dumbDJ"
        target="_blank"
        rel="noreferrer"
      >
        Source on GitHub
      </a>
    </footer>
  );
}
