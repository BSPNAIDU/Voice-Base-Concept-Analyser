import librosa
import librosa.display
import matplotlib.pyplot as plt

from pathlib import Path


# ============================================================
# BASE DIRECTORIES
# ============================================================

# Get the folder where waveform.py is located.
BASE_DIR = Path(__file__).resolve().parent

# Store waveform inside:
# VBCUA/backend/reports/

REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# GENERATE AUDIO WAVEFORM
# ============================================================

def generate_waveform(audio_path):

    # Convert incoming path to Path object
    audio_path = Path(audio_path)

    # Make sure audio path is absolute
    if not audio_path.is_absolute():

        audio_path = (
            Path.cwd() / audio_path
        ).resolve()


    # ========================================================
    # LOAD AUDIO
    # ========================================================

    y, sr = librosa.load(
        str(audio_path),
        sr=None
    )


    # ========================================================
    # CREATE WAVEFORM
    # ========================================================

    plt.figure(
        figsize=(10, 3)
    )

    librosa.display.waveshow(
        y,
        sr=sr
    )

    plt.title(
        "Audio Waveform"
    )

    plt.xlabel(
        "Time"
    )

    plt.ylabel(
        "Amplitude"
    )

    plt.tight_layout()


    # ========================================================
    # SAVE WAVEFORM
    # ========================================================

    image_path = (
        REPORT_DIR / "waveform.png"
    )


    plt.savefig(
        str(image_path),
        dpi=150,
        bbox_inches="tight"
    )


    plt.close()


    # ========================================================
    # VERIFY FILE
    # ========================================================

    if not image_path.exists():

        raise FileNotFoundError(
            f"Waveform was not created: {image_path}"
        )


    # Return absolute path
    return str(
        image_path.resolve()
    )