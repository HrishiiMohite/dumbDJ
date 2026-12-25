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

import { useEffect, useState } from "react";
import { getHealth, type Health } from "./api/client";
import Footer from "./components/Footer";
import SingleSong from "./pages/SingleSong";

export default function App() {
  const [health, setHealth] = useState<Health | null>(null);
  const [offline, setOffline] = useState(false);

  useEffect(() => {
    getHealth()
      .then(setHealth)
      .catch(() => setOffline(true));
  }, []);

  return (
    <div className="page">
      <header className="header">
        <h1>dumbDJ</h1>
        <p className="status">
          {health && `Server running · ${health.label}`}
          {offline && "Cannot reach the local server. Start it with ./run.sh"}
          {!health && !offline && "Connecting…"}
        </p>
      </header>
      <main>
        <SingleSong />
      </main>
      <Footer />
    </div>
  );
}
