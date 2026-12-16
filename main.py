#####################################################################################################
# Purpose: Entry point of the Audio Noise Reduction System application.
# This is like the `App` class (with `public static void main(String[] args)`) in Java:
#
# Helpful project docs:
# - Read `README.md` to understand the repository structure and file purposes.
# - Read `docs/project_specifications.md` to understand the project architecture.
# - Read `CONTRIBUTION.md` before contributing to the project.
#####################################################################################################

import config
from src import analysis, filters, inputs, output


def main() -> None:
    """Run the end-to-end audio noise reduction pipeline."""
    print("[1/6] Acquiring and preparing audio...")
    clean_audio, noisy_audio, sample_rate = inputs.acquire_and_prepare_audio()

    print("[2/6] Creating timestamped output directories...")
    dirs = output.create_run_directories(config.OUTPUT_BASE_DIR)
    run_dir = dirs["run_dir"]
    audio_dir = dirs["audio_dir"]
    graphs_dir = dirs["graphs_dir"]
    timestamp = dirs["timestamp"]

    print("[3/6] Running IIR and FIR band-pass filters...")
    filter_results = filters.run_filters(
        noisy_audio,
        sample_rate=sample_rate,
        output_dir=graphs_dir,
    )

    print("[4/6] Computing SNR/MSE metrics and signal analysis plots...")
    analysis_results = analysis.analyze_audio(
        clean_audio,
        noisy_audio,
        filter_results,
        sample_rate=sample_rate,
        output_dir=graphs_dir,
    )

    print("[5/6] Saving output .wav files...")
    saved_audio = output.save_audio_files(
        audio_dir=audio_dir,
        timestamp=timestamp,
        sample_rate=sample_rate,
        clean_audio=clean_audio,
        noisy_audio=noisy_audio,
        iir_audio=filter_results["iir_audio"],
        fir_audio=filter_results["fir_audio"],
    )

    if config.GENERATE_REPORT:
        print("[6/6] Generating PDF report...")
        report_path = output.generate_pdf_report(
            run_dir=run_dir,
            timestamp=timestamp,
            sample_rate=sample_rate,
            clean_audio=clean_audio,
            noisy_audio=noisy_audio,
            filter_results=filter_results,
            analysis_results=analysis_results,
            saved_audio_paths=saved_audio,
        )
        print(f"Report saved: {report_path}")
    else:
        print("[6/6] PDF report generation disabled in config.py.")

    if config.PLAY_AUDIO:
        output.play_audio_comparison(
            sample_rate=sample_rate,
            noisy_audio=noisy_audio,
            iir_audio=filter_results["iir_audio"],
            fir_audio=filter_results["fir_audio"],
        )

    print(f"Done. All run outputs saved in: {run_dir}")


if __name__ == "__main__":
    main()
