from pathlib import Path
from urllib.request import urlopen
from itertools import islice
import tarfile
import zstandard as zstd

url = "https://ftp.musicbrainz.org/pub/musicbrainz/listenbrainz/incremental/listenbrainz-dump-2861-20261220-000003-incremental/listenbrainz-listens-dump-2861-20261220-000003-incremental.tar.zst"
output = Path("data/raw/0.listens")
output.parent.mkdir(parents=True, exist_ok=True)
count = 0
print("Downloading listening records...", flush=True)
with urlopen(url, timeout=60) as response:
    with zstd.ZstdDecompressor().stream_reader(response) as reader:
        with tarfile.open(fileobj=reader, mode="r|") as archive:
            for member in archive:
                if member.isfile() and member.name.endswith("0.listens"):
                    with output.open("wb") as file:
                        for line in islice(archive.extractfile(member), 50000):
                            file.write(line)
                            count += 1
                    break
if not count:
    raise RuntimeError("No listening records found")
print(f"Saved {count} listening records.")
