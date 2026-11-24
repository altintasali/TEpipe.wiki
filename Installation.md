# Installation

TEpipe needs one environment holding `snakemake` and every analysis tool
(STAR, samtools, RSeQC, TrimGalore!, StringTie, TEtranscripts/TElocal,
MultiQC, DESeq2, UCSC tools). There are two ways to get it; both give the same
environment, built from `workflow/environment.yaml`.

- **Option A** (recommended): a pre-built tarball. No conda, no solver; needs
  only `bash`, `curl` and `tar`.
- **Option B**: build it yourself with conda (conda 23.10 or newer).

Because every tool lives in this one environment, no `--sdm conda` is needed
and nothing is downloaded or solved per run.

## Option A: pre-built environment

Every GitHub release ships the complete environment as
`tepipe-<version>-env.tar.gz` (Linux x86_64), built in CI. The helper script
downloads and unpacks it:

```bash
git clone https://github.com/altintasali/TEpipe.git
cd TEpipe
./workflow/scripts/install-env.sh          # latest release into ~/software/tepipe-env
source workflow/scripts/activate-env.sh    # activate it in the current shell
```

`install-env.sh` options:

| Flag | Meaning |
|---|---|
| `-o PREFIX` | install somewhere else, e.g. shared cluster storage (default `~/software/tepipe-env`) |
| `-r vX.Y.Z` | fetch a specific release instead of the latest |
| `-f` | overwrite even if `PREFIX` holds unrelated files, and skip the platform check |

Re-running `install-env.sh` replaces an existing install (it prints a
warning); `-f` is only needed when the target directory holds something else.

If you used `-o`, activate with the same path:
`source workflow/scripts/activate-env.sh /path/to/env`. Activation prints a
one-line confirmation and stops with a reinstall hint if the environment looks
incomplete. On SLURM compute nodes you can instead put the environment first
on your `PATH`: `export PATH="/path/to/env/bin:$PATH"`.

## Option B: build it with conda

Requires conda, e.g. [Miniforge](https://github.com/conda-forge/miniforge) or
Miniconda. conda 23.10 or newer already uses the fast libmamba solver, so
mamba is optional.

```bash
git clone https://github.com/altintasali/TEpipe.git
cd TEpipe
conda env create -f workflow/environment.yaml
conda activate tepipe
```

## Check the install

```bash
snakemake --configfile config/test.yaml -n          # dry run: parses the config, prints the plan
snakemake --configfile config/test.yaml --cores 4   # runs the bundled tiny test dataset
```

See [Running the Pipeline](Running-the-Pipeline) for the test profile and
partial targets.

## Upgrading

- `git pull` in your checkout, then re-run `install-env.sh` (Option A) or
  `conda env update -f workflow/environment.yaml` (Option B).
- Your `input/config.yaml` and `input/samples.csv` are gitignored, so a pull
  never touches them. Compare them with `config/config.example.yaml` after an
  upgrade to pick up new keys.
- **From TEtranscripts-pipe (v0.15.1 or older):** the repository, CLI script,
  conda environment and tarball were renamed to TEpipe / `tepipe` in v0.16.0.
  Update job scripts that call `workflow/scripts/tetranscripts-pipe` or
  activate the old environment. An old install at
  `~/software/tetranscripts-pipe-env` is left in place; delete it once you
  have switched. Existing configs and results stay compatible.
