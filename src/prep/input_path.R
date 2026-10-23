# Shared original-object lookup; readRDS transparently reads gzip-compressed RDS.
find_paper1_rds <- function(data_root) {
  explicit <- Sys.getenv('LIVER_ZONATION_SEURAT_INPUT', unset='')
  if(nzchar(explicit)) {
    if(!file.exists(explicit) || dir.exists(explicit)) stop('Missing Seurat input: ',explicit)
    return(explicit)
  }
  name <- 'GSE202379_SeuratObject_AllCells.rds'
  candidates <- c(file.path(data_root,'raw',name,name),
                  file.path(data_root,'raw',name),file.path(data_root,'raw',paste0(name,'.gz')))
  available <- candidates[file.exists(candidates) & !dir.exists(candidates)]
  if(!length(available)) stop('Missing original Seurat object; run scripts/download_data.sh first.')
  available[1]
}
