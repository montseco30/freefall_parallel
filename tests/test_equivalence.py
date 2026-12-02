from src.free_fall_parallel import run_experiment


def test_serial_parallel_equivalence():
    serial_results, _ = run_experiment(num_masses=200, cores=1, output_csv=None)
    parallel_results, _ = run_experiment(num_masses=200, cores=4, output_csv=None)

    assert len(serial_results) == len(parallel_results)

    for s_row, p_row in zip(serial_results, parallel_results):
        assert s_row["mass"] == p_row["mass"]
        assert s_row["drag"] == p_row["drag"]
        assert s_row["fall_time"] == p_row["fall_time"]
        assert s_row["final_velocity"] == p_row["final_velocity"]