# Canary Judge

The delivery lesson moved releases from "deploy and hope" to small, measured steps: a canary
compared with the baseline that runs beside it, a rollout that advances only on good evidence
and goes back to zero on bad evidence. The architecture lesson added the anti-corruption layer
that keeps a legacy model from leaking into a new bounded context. This kata turns both into
code you can test. Press **Enter** to create the kata folder and open it.
