.RECIPEPREFIX := >
.PHONY: seed eval test demo

seed:
> bash scripts/seed.sh

eval: seed
> python -m agentguard.attacks.run_attacks

test:
> python -m pytest -q

demo: seed test eval
