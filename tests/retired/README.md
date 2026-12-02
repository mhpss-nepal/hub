# Retired tests (QC 2 Dec 2026)

These tests no longer describe the live hub. They were moved here, not deleted, so the
history and the reasons stay readable. The QC workflow (`.github/workflows/qc-tests.yml`)
does not run this folder.

| Test | Why retired |
|---|---|
| test_i18n_per_layer_default.py, test_ward_field.py | Need a harness at `/root/mhpss-nepal-work/...` that only existed on the Thar Lay server (removed 15 Nov 2026). |
| test_trial_scope.py, test_source_navigation.py | Lock the October trial rail to 3 destinations; the rail has carried 8 since the 19 Nov field rollout (grief, directory, team, ...). |
| test_landing_correction.py, test_all_homes_scope.py, test_historical_baseline.py, test_dashboard_visual_contract.py, test_field_output_home.py | Byte or hash locks against October base commits (`649dac3`, `47f66df`, ...). Every intended change since then (store.js 0.8.0, shared system bar, layer2 navigation) breaks them, so they had stopped telling a real regression from a planned change. |

What still guards the same ground: test_two_doors.py, test_l2_frame.py, test_system_bar.py,
test_dashboard_summary.py, test_store_data_path_contract.py, test_hub_read_scoping.py and
the other active tests at the repository root and in `tests/`.
