# Performance tuning: Paper / Spigot / Bukkit (annotated)

Defaults below were read from a fresh **Paper 26.3-178** config (key defaults re-checked unchanged on 26.3-237, 2026-11-01). Always profile first
(`/spark profiler start --timeout 120`, then open the link) and change what the profile blames.

## Investigation procedure ("make it run better without hurting gameplay")
Investigate first, report ranked findings with absolute numbers, and only change things after the owner agrees.
1. **Baseline:** MSPT median/p95/max, process CPU, heap used vs committed, chunks/entities per world, players online
   (bots count). A 1-2 ms median with 40-70 ms max means the problem is spikes, not load: say so honestly.
2. **Main-thread profile:** `spark profiler start --timeout 90 --ignore-sleeping` (server thread only). Do NOT use
   `--thread *` for this: it samples wall-clock, so every idle thread shows 100% and nothing is readable.
3. **Spike profile:** `spark profiler start --timeout 240 --only-ticks-over 25`. The "plugins" tab of this one names the
   plugin behind the lag spikes directly (it can be your own plugin).
4. **Memory outside the heap:** compare the systemd `MemoryMax=` with the real JVM footprint (heap + ~2-3 GB native).
   Check `/sys/fs/cgroup/system.slice/<unit>.service/memory.{max,current,swap.current,events}` and `VmSwap` in
   `/proc/<pid>/status`. Any `max` events or swap use means the cap is pushing the server into swap, which causes random stalls;
   set MemoryMax to at least heap + 3 GB and lower `vm.swappiness`.
5. **Cheap wins:** `forceload query` in every world (leftover test areas tick forever), unconfigured plugins (placeholder API
   keys, no bot token), CoreProtect DB size/age and natural-event logging, backup size × KEEP and the compressor actually in use.
6. Split recommendations into "no gameplay change" and "would change gameplay" (view/sim distance, mob caps, hopper
   speed, spawner AI). Only push the first group.

### Reading a spark profile from the agent
Open the link in the browser tool. `.node-info` elements expand on click, but React reuses DOM nodes, so track expanded
nodes by their ancestor path text (not a dataset flag), expand everything >= 2%, then dump name + percent with depth to a
file. The "plugins" button gives the per-plugin split.

### Profiling without spark (JFR: nothing appears in anyone's chat)
spark tells every op that a profiler started and posts its link in chat. When the owner is streaming or wants a quiet
chat, use the JDK's Flight Recorder instead; it needs no plugin, no permission change and no restart.
1. **Find the right JVM by its working directory:** for each `pgrep -x java`, compare `readlink /proc/<pid>/cwd` with the
   server directory. Matching on `paper` in the command line also catches scratch and test servers on the same box, and
   a profile of one of those looks entirely plausible. Print the pid and cwd before starting.
2. `jcmd <pid> JFR.start name=live duration=180s settings=profile filename=<out>.jfr` (stops by itself; `JFR.check` shows
   whether it is still running). Put a bot or the player at the spot under test for the duration.
3. `jfr print --json --stack-depth 300 --events jdk.ExecutionSample <out>.jfr`. The default depth is 5 frames, which cuts
   every stack off below the tick loop and makes each inclusive share read a few percent.
4. Keep the samples whose `sampledThread.javaName` is `Server thread` and count, per sample, whether a frame name occurs
   anywhere in its stack: tick phases (`ServerLevel.tick`, `ServerChunkCache.tickChunks`, `optimiseRandomTick`,
   `NaturalSpawner.`, `tickBlockEntities`, `tickNonPassenger`, `CraftScheduler.mainThreadHeartbeat`,
   `ServerGamePacketListenerImpl.handle`) and plugin package prefixes. For a plugin, the outermost frame in its package
   names the task or listener responsible.
5. JFR samples only running threads, so shares are of BUSY main-thread time: multiply by MSPT / 50 for the share of a
   tick. 5% of the busy time at 2.4 ms MSPT is about 0.1 ms.
6. GC pauses come from the same file: `jfr print --events jdk.GarbageCollection <out>.jfr` (`longestPause`).

### Measurement pitfalls
- `spark tickmonitor --threshold-tick N` counts the whole 50 ms tick interval including sleep, so it reports every tick
  as about 50 ms and floods the console. Turn it off again right away (`spark tickmonitor` toggles it); use the spike profile instead.
- With Aikar's `-XX:+PerfDisableSharedMem`, `jstat` can't attach ("Could not map vmid"). `jcmd <pid> GC.heap_info` still works.

## Measure
| Command (spark is bundled with Paper) | Use |
|---|---|
| `/spark tps` | TPS + MSPT percentiles. MSPT p95 < 50 ms is healthy |
| `/spark profiler start --timeout 120 --ignore-sleeping` | Main-thread CPU flame graph. Wide frames = cost |
| `/spark profiler start --only-ticks-over 25` | Profile only laggy ticks (spikes) |
| `/spark heapsummary` | What's on the heap |
| `/spark gc` | GC pause history |
| `/paper entity list` / `/paper chunkinfo` | Entity hotspots by chunk/world |
| `/mspt` | Quick MSPT readout |

## server.properties
| Key | Default | Recommend | Why |
|---|---|---|---|
| `simulation-distance` | 10 | 5–7 | Ticking radius: the biggest CPU lever |
| `view-distance` | 10 | 8–12 | Mostly bandwidth/memory, not tick time |
| `sync-chunk-writes` | true | false | Paper's I/O is safe async |
| `network-compression-threshold` | 256 | 256 (512 on LAN/proxy) | |
| `pause-when-empty-seconds` | -1 on Paper | 60 if you want idle CPU savings | Vanilla 1.21.2+ feature |
| `entity-broadcast-range-percentage` | 100 | 75 | Less entity tracking traffic |

## paper-world-defaults.yml
| Path | Default (26.3) | Recommend | Note |
|---|---|---|---|
| `environment.optimize-explosions` | false | **true** | Same result, much cheaper TNT/creeper |
| `misc.redstone-implementation` | VANILLA | ALTERNATE_CURRENT | Big win on redstone servers. Rare contraptions behave differently |
| `misc.update-pathfinding-on-block-update` | true | false | Large CPU saving on busy mob farms |
| `collisions.max-entity-collisions` | 8 | 2 | Crammed animal pens |
| `collisions.fix-climbing-bypassing-cramming-rule` | false | true | Closes a cramming exploit |
| `chunks.max-auto-save-chunks-per-tick` | 24 | 8–24 | Lower if autosave spikes |
| `chunks.prevent-moving-into-unloaded-chunks` | false | true | Stops elytra/boat lag and dupes at chunk edges |
| `chunks.entity-per-chunk-save-limit` | per-type map | cap arrows/xp_orb/snowball/etc. ~16 | Prevents entity bombs in saved chunks |
| `entities.spawning.per-player-mob-spawns` | true | true | Fair mob caps |
| `entities.spawning.despawn-ranges` | vanilla | soft 30 / hard 56 for monsters | Fewer idle mobs |
| `entities.spawning.alt-item-despawn-rate` | off | enable for cobblestone/netherrack etc. (300 ticks) | Item spam |
| `tick-rates.mob-spawner` | 1 | 2 | Halves spawner checks |
| `tick-rates.grass-spread` | 1 | 4 | Cheap win |
| `tick-rates.container-update` | 1 | 1 | Raising this causes visible desyncs, so leave it |
| `hopper.disable-move-event` | false | true **if** no plugin needs InventoryMoveItemEvent | Hopper-heavy servers. Breaks some protection/logging plugins |
| `entities.armor-stands.tick` | true | false if no plugin/redstone needs it | |

## paper-global.yml
- `chunk-system.worker-threads` / `io-threads`: default auto. Set explicitly only on shared hosts.
- `proxies.velocity.*`: see SKILL.md §4.4.
- `spark.enabled: true`: keep it.

## spigot.yml
```yaml
world-settings:
  default:
    entity-activation-range: {animals: 16, monsters: 24, raiders: 48, misc: 8, water: 8, villagers: 16, flying-monsters: 48}
    entity-tracking-range: {players: 48, animals: 48, monsters: 48, misc: 32, other: 64}
    merge-radius: {item: 3.5, exp: 4.0}
    ticks-per: {hopper-transfer: 8, hopper-check: 1}     # vanilla speed is 8; don't slow hoppers players rely on
    nerf-spawner-mobs: false   # true = big win on farm servers, but mobs from spawners have no AI
```
Villager activation below 16 breaks trading halls and iron farms.

## bukkit.yml
```yaml
spawn-limits: {monsters: 50, animals: 10, water-animals: 5, water-ambient: 10, water-underground-creature: 5, axolotls: 5, ambient: 1}
ticks-per: {monster-spawns: 2, animal-spawns: 400, water-spawns: 400, ambient-spawns: 400}
chunk-gc: {period-in-ticks: 400}
```
Lower caps reduce hostile density, so tell players if survival difficulty matters to them.

## Purpur extras (purpur.yml)
`settings.use-alternate-keepalive: true` (fewer false timeouts), per-mob AI toggles, `dolphin.disable-treasure-searching: true`,
`zombie.aggressive-towards-villager-when-lagging: false`.

## JVM
- Use Paper's published flags (Aikar's G1). Keep heap ≤ ~12 GB on Paper. More heap means longer GCs.
- JDK 25: `-XX:+UseCompactObjectHeaders` saves heap. Test it first.
- ZGC (`-XX:+UseZGC`) for very large heaps. **No `-XX:+ZGenerational`** (obsolete since JDK 24).
- Add `-Xlog:gc*:file=logs/gc.log:time,uptime:filecount=5,filesize=10M` when chasing GC issues.

## Typical root causes from spark
| Hot frame | Fix |
|---|---|
| `EntityTickList` / mob AI | Lower activation ranges, caps, farm limits (`entity-per-chunk-save-limit`) |
| `HopperBlockEntity` | hopper-transfer, `disable-move-event`, item-filter farms instead of hopper chains |
| `RedStoneWireBlock` | ALTERNATE_CURRENT |
| `ChunkMap` / worldgen | Pre-generate with Chunky, add a world border |
| A plugin package | Update it, configure it, or replace it |
| `CraftWorld.locateNearestBiome` / `BiomeSource.findClosestBiome3d` from a plugin task | Biome search on the main thread (RTP/wild caches). Bound radius/step, refill less often, don't count bots as players, run it lazily |
| `PathNavigation` | `update-pathfinding-on-block-update: false` |
