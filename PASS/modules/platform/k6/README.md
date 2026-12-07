# k6 local ranking load test

This fixture is synthetic-only and must stay isolated from `cirvalt_p01` and the physical P01 Core.

1. Create a separate PostgreSQL database named `cirvalt_p01_k6` and apply the normal migration.
2. Load `PASS/legacy/platform/.env.local` in a shell, replace only `CIRVALT_DATABASE_URL`'s database with `cirvalt_p01_k6`, then run `migrate.py` and `K6_SEED_COUNT=1000 python PASS/modules/platform/k6/seed.py`.
3. Start the same FastAPI app on `127.0.0.1:8766` with trusted host `localhost,127.0.0.1`, origins `http://127.0.0.1:8766,http://localhost:8766`, and `CIRVALT_SITE_DIR` pointing to the main repository's `IMPACT/site/`.
4. Run `k6 run --summary-export=PASS/modules/platform/k6/../../IMPACT/modules/evidence/load-test/summary.json PASS/modules/platform/k6/load.js`.

The script ramps offered iterations per second to 10%, 20%, 40%, 70%, and 100% of `PEAK_RATE` (default 150). Each iteration queries ranking and one public profile; one in ten also checks health. k6 reports actual HTTP requests per second separately from the offered iteration rate. Thresholds are explicit in `load.js`. The seeded profiles are conspicuously named `K6 SINTÉTICO` and have only synthetic ledger rows tied to a draft test policy. They are not station evidence, calibrated points, or real participants.

The database can be emptied by dropping only `cirvalt_p01_k6`. Never point `seed.py` at another database; it refuses any DB name other than that fixture.

## Platform ↔ Core integration

Run `PASS/legacy/.venv/bin/python PASS/modules/platform/k6/core_integration.py` after creating the K6 fixture. It starts disposable local instances of the real Core server and Platform API, then tests PostgreSQL signup, concurrent claims for one displayed code, idempotent replay, code reuse rejection, and the displayed `123-456` format. All Core SQLite state is temporary; it never connects to the P01 station. The test script restores the K6 database to its exact 1,000 seeded users.
