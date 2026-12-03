# Renting a dedicated machine for a Minecraft server

Use when the owner (or a client) wants the server moved to a rented box with SSH and full control.
"Dedicated" means the **whole physical machine**: KVM "root servers" with dedicated cores (netcup RS), VDS and cloud
VPS do not count, even when a listing says "dedicated resources". Say so when you mention one.

## Procedure
1. **Size it from the live server**, not a guess. Read `server.properties` (max-players, view/simulation distance),
   `du -sh world plugins`, the plugin count, current heap, and any SQLite DBs that would need to become MariaDB for a
   multi-server network.
2. **Pick the architecture from the player count:**
   | Players | Shape | Box |
   |---|---|---|
   | ~30-60 | one Paper instance | 4-6 fast cores, 32 GB, SSD/NVMe |
   | ~100 | one Paper instance (heap ~10 GB, view 10 / sim 6, pre-generated world) | 8-core Zen 3+ (5800X class), 64 GB |
   | 500 | Velocity + 3-4 Paper backends, shared MariaDB | 16-core Zen 4/5 (9950X class), 128 GB+, game DDoS protection |
   Folia ships STABLE builds since 2026-11-15, but only consider it if every plugin declares `folia-supported: true`.
3. **Rank the hardware the way Minecraft uses it:** single-thread clock first (one main thread per world), then RAM,
   then disk. Old many-core Xeons (E5-26xx, dual 5xxx) and low-clock chips (Xeon D at 3.0 GHz) lag at any core count.
   HDD storage is workable only when RAM is well above the world size, because the page cache serves the chunk reads.
   Name the trade-off when you offer an HDD box.
4. **Survey widely before recommending.** A thin shortlist gets sent back, so check 15-20
   providers on the first pass (list below) and bring in-stock alternatives at, under and just above the budget.
5. **Verify price and stock live** (recipes below). Only quote a price as orderable if it is the in-stock combo's total.
6. **Present tiers**: in stock now under budget / sold out (watch it) / worth stretching for / ruled out (one-line
   reasons). Each pick: CPU, cores, RAM, storage type, location (latency to where the players are), monthly +
   setup, DDoS protection, and whether the price was read live or from a stale aggregator (give its age).
7. **Ordering:** the owner places and pays for the order themselves; the agent never handles payment. If what they want
   is sold out, set up a stock watcher instead of re-running order briefs.
8. **After purchase:** Ubuntu LTS, key-only SSH + Tailscale for the admin/agent box, ufw (25565/tcp, voice UDP), dedicated user and the
   systemd unit from `ops-templates.md`, copy the server, test boot, off-box restic backups, then repoint DNS with a
   restart notice.

## Verifying OVH / Kimsufi / SoYouStart (public API, no key)
- Catalog: `https://api.us.ovhcloud.com/1.0/order/catalog/public/eco?ovhSubsidiary=US` (also `ca.api.ovh.com/1.0` with
  `WE`/`CA`). Prices are in 1e-8 of the currency; use the pricing with `interval==1`, `commitment==0`, `'renew' in capacities`.
  Memory and storage add-ons are separate planCodes `<option>-<planCode>` with their own monthly price.
- Stock: `https://api.us.ovhcloud.com/1.0/dedicated/server/datacenter/availabilities?planCode=<plan>` returns one row
  per memory+storage combo with per-datacenter availability (US: `vin` Vint Hill VA, `hil` Hillsboro OR).
  `unavailable`, `unknown` and `comingSoon` all mean not orderable (the site greys the location out).
- **The base price is not the price.** OVH often stocks only the expensive storage add-on of a plan; a $30 plan can be
  $94 in the only combo in stock. Price the exact in-stock combo (base + memory add-on + storage add-on).
- Sweep every plan under a cap in one go: load the catalog, then fetch availabilities for each plan in a thread pool,
  keep combos with an orderable US datacenter, and add the add-on prices (match addon planCodes that start with
  `<memory>-` / `<storage>-` and contain the planCode). Print sorted by effective price.
- Black Friday "limited edition" (KS-LE-*) lines sell out within a day; Kimsufi restocks come in short windows, so a
  cron watcher beats manual checks (pattern in `agent-computer-use-briefs`).

## Reading other providers
- Machine-readable lists: FDC `https://fdcservers.net/offers.md` (markdown table of every offer with price and stock);
  DataWagon, Dedispec, ColoCrossing specials and Hivelocity pricing render fine in the browser tool (read `tr` rows or
  `innerText`).
- Several sites (NOCIX, LowEndTalk, ColoCrossing's order portal) sit behind a Cloudflare bot check that the headless
  browser and curl do not pass. Fall back to aggregators (stackrates.ai, comparegeeks.com, servermarket.dev,
  serverhunter) and state the data's age.
- Black Friday / flash deals: search LowEndTalk offer threads and LowEndBox; read the comments for "out of stock".

## US budget landscape (snapshot 2026-11; re-verify before quoting)
- **~$20-31, OVH eco:** Kimsufi KS-5 / KS-5-A, SoYouStart SYS-1 (NVMe configs mostly sold out); KS-LE-5 (6c, 64 GB, HDD,
  Hillsboro); KS-1-B (Xeon D 3.0 GHz + HDD, avoid).
- **~$35-50, in stock:** DataWagon NYC/Chicago (E3-1240v3/1270v3, 32 GB, SSD, DDoS + IPMI included, no contract);
  ColoCrossing specials (Buffalo/LA, $25-29 deals vanish fast); NOCIX Kansas City (Ryzen 7 5800H 32 GB NVMe ~$45);
  ReliableSite clearance from $49 (game-focused DDoS).
- **Over $50:** OneProvider NY ($61), phoenixNAP ($56), Hivelocity ($65), OVH Rise-GAME (5800X 64 GB ~$88 first year),
  Pine Hosting (7700/96 GB ~$140), Vultr bare metal ($120), Clouvider ($130).
- **500-player class:** OVH GAME-2 (9950X3D, Minecraft-aware DDoS), berrybyte Metal Dallas (9950X 192 GB), GameServerKings.
- **Ruled out for US players:** Hetzner (EU only). Old-CPU budget hosts (Dedispec, Wholesale Internet, NOCIX legacy) are
  cheap but lag.
