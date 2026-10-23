#!/usr/bin/env Rscript
# Robust extraction of Paper 1 hepatocytes + metadata for the Python pipeline.
# Auto-detects the cell-type and stage columns (no manual editing).
# Run from the repo root:   Rscript src/prep/01_extract_paper1_hepatocytes.R
suppressMessages({ library(SeuratObject); library(Matrix) })

# Run from the repository root, consistently with the other extraction scripts.
ROOT <- normalizePath(".")
DATA_ROOT <- Sys.getenv("LIVER_ZONATION_DATA_ROOT", unset=file.path(ROOT, "data"))
RESULTS   <- Sys.getenv("LIVER_ZONATION_RESULTS_ROOT", unset=file.path(ROOT, "results"))
RAW      <- file.path(DATA_ROOT, "raw")
PROC_P1  <- file.path(DATA_ROOT, "processed", "paper1")

source(file.path(ROOT,"src","prep","input_path.R"))
rds <- find_paper1_rds(DATA_ROOT)
cat("Reading",rds,"...\n"); obj <- readRDS(rds)
cat("class:", class(obj)[1], "| cells:", ncol(obj), "| genes:", nrow(obj), "\n")

md <- obj@meta.data
md$.ident <- as.character(Idents(obj))                 # identity as an extra candidate
low <- function(x) tolower(as.character(x))

dir.create(PROC_P1, recursive = TRUE, showWarnings = FALSE)
dir.create(RESULTS, recursive = TRUE, showWarnings = FALSE)

# ---- preview every categorical column so we can always see the structure ----
sink(file.path(RESULTS, "meta_preview.txt"))
cat("== meta.data columns ==\n"); print(colnames(md))
for (c in colnames(md)) {
  v <- md[[c]]
  if (is.factor(v) || is.character(v)) {
    u <- sort(table(as.character(v)), decreasing = TRUE)
    if (length(u) <= 40) { cat("\n[", c, "]\n"); print(u) }
  }
}
sink()

# ---- auto-detect the cell-type column (one whose values include 'hepato...') ----
ct_col <- NA
for (c in colnames(md)) if (any(grepl("hepato", low(md[[c]])))) { ct_col <- c; break }
if (is.na(ct_col)) stop("No column has a 'hepato...' label; inspect results/meta_preview.txt.")
labs <- unique(as.character(md[[ct_col]]))
hep_labels <- labs[grepl("hepato", low(labs))]

# ---- auto-detect the stage column (most matches to known stage tokens) ----
tokens <- c("healthy","control","normal","nafld","masld","nash","mash",
            "steato","cirrho","fibro","end")
sc <- sapply(colnames(md), function(c){ u <- unique(low(md[[c]]))
        sum(sapply(tokens, function(tk) any(grepl(tk, u)))) })
stage_col <- names(which.max(sc))
cat("cell-type column:", ct_col, "| hepatocyte labels:", paste(hep_labels, collapse=", "), "\n")
cat("stage column    :", stage_col, "(", max(sc), "stage tokens matched )\n")

# ---- subset hepatocytes + export ----
keep <- rownames(md)[ as.character(md[[ct_col]]) %in% hep_labels ]
hep  <- subset(obj, cells = keep)
cat("hepatocytes kept:", ncol(hep), "(paper reports ~69,426)\n")

if (!("RNA" %in% Assays(hep))) stop("The Seurat object has no RNA assay; raw-count extraction cannot continue.")
if (inherits(hep[["RNA"]], "Assay5")) hep[["RNA"]] <- JoinLayers(hep[["RNA"]])
counts <- tryCatch(LayerData(hep, assay = "RNA", layer = "counts"),
                   error = function(e) GetAssayData(hep, assay = "RNA", slot = "counts"))
if (!all(counts@x == round(counts@x))) stop("RNA counts are not integer-valued; expected raw UMIs.")
Matrix::writeMM(counts, file.path(PROC_P1, "counts.mtx"))
writeLines(rownames(counts), file.path(PROC_P1, "genes.txt"))
writeLines(colnames(counts), file.path(PROC_P1, "barcodes.txt"))

hm <- hep@meta.data
out <- data.frame(cell_id = rownames(hm),
                  cell_type = as.character(hm[[ct_col]]),
                  stage = as.character(hm[[stage_col]]))
write.csv(out, file.path(PROC_P1, "cell_metadata.csv"), row.names = FALSE)
write.csv(cbind(cell_id = rownames(md), md), file.path(PROC_P1, "metadata_all_cells.csv"), row.names = FALSE)
cat("\nWrote data/processed/paper1/{counts.mtx, genes.txt, barcodes.txt, cell_metadata.csv, metadata_all_cells.csv}\n")
cat("Check results/meta_preview.txt to confirm the auto-detected columns look right.\n")
