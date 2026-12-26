# High Noon on the Rug — robot vacuum vs one stubborn sock

[![make.fun](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/bmbngn/wordless-vacuum-sock-duel-1226/rank.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)
[![reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/bmbngn/wordless-vacuum-sock-duel-1226/reward.svg)](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)

A wordless western duel on a living-room rug: a round teal robot vacuum
and one lone striped sock, both in cowboy hats, glare at each other
across a tumbleweed under a high-noon sun. The vacuum's side brush hovers
like a gunslinger's hand; the sock digs its toe into the rug and refuses
to move. No text appears anywhere in the picture.

`main.py` is a pure-standard-library renderer (hand-rolled shape
rasteriser plus a `zlib`/`struct` PNG writer) that draws the 1024×1024
scene and writes it to `/output/entry.png`, honouring `OUTPUT_PATH` when
set and falling back to a local `entry.png` outside the harness.

Run it with:

```sh
python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
