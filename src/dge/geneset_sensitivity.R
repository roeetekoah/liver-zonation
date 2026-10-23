# Focused sensitivity of the existing CYP association, without changing its primary model.
# Same expression universe and ten-set BH family as the primary CPM CAMERA test.
# mROAST uses the original ten-set family on TMM log-CPM, 9,999 rotations, seed 0.
suppressMessages({library(limma); library(edgeR)})
root <- getwd()
p1 <- file.path(Sys.getenv('LIVER_ZONATION_DATA_ROOT',file.path(root,'data')),'processed','paper1')
out <- file.path(Sys.getenv('LIVER_ZONATION_RESULTS_ROOT',file.path(root,'results')),'tables','analysis')
# The primary script fixes the cohort, expression universe and gene-set definitions.
source(file.path(root,'src','dge','geneset_camera.R'))
base_logcpm <- logcpm; base_design <- design; base_F <- F; base_donors <- donors
base_pb <- as.matrix(read.csv(file.path(p1,'pseudobulk_hep_by_donor.csv'),row.names=1,check.names=FALSE))
base_pb <- base_pb[rownames(base_logcpm),base_donors,drop=FALSE]
bq <- read.csv(file.path(out,'batch_qc.csv')); bq$donor <- as.character(bq$donor)
run <- factor(bq$run[match(base_donors,bq$donor)])
rows <- list()
check <- function(label, keep, adjust_run=FALSE, rotations=FALSE) {
  f <- base_F[keep]; d <- if(adjust_run) model.matrix(~run[keep]+f) else model.matrix(~f)
  rank <- qr(d)$rank
  if(rank<ncol(d) || nrow(d)-rank<2) {
    rows[[length(rows)+1]] <<- data.frame(scenario=label,n=sum(keep),rank=rank,columns=ncol(d),
      test='CAMERA_CPM',direction=NA,p=NA,FDR=NA,status='not_estimable')
    return(invisible(NULL))
  }
  cam <- camera(base_logcpm[,keep,drop=FALSE],idx,d,contrast=ncol(d),inter.gene.cor=0.01,use.ranks=FALSE)
  x <- cam['xenobiotic_CYP',]
  rows[[length(rows)+1]] <<- data.frame(scenario=label,n=sum(keep),rank=rank,columns=ncol(d),
    test='CAMERA_CPM',direction=x$Direction,p=x$PValue,FDR=x$FDR,status='ok')
  if(rotations) {
    y <- calcNormFactors(DGEList(counts=base_pb[,keep,drop=FALSE]),method='TMM')
    z <- cpm(y,log=TRUE,prior.count=1)
    set.seed(0)
    ro <- mroast(z,idx,d,contrast=ncol(d),nrot=9999,set.statistic='mean')
    x <- ro['xenobiotic_CYP',]
    rows[[length(rows)+1]] <<- data.frame(scenario=label,n=sum(keep),rank=rank,columns=ncol(d),
      test='mROAST_TMM',direction=x$Direction,p=x$PValue,FDR=x$FDR,status='ok')
  }
}
check('all_F0_F4',rep(TRUE,length(base_F)),rotations=TRUE)
check('exclude_F0',base_F>0,rotations=TRUE)
for(i in seq_along(base_donors)) check(paste0('omit_',base_donors[i]),seq_along(base_donors)!=i,
                                      rotations=base_F[i]==4)
check('run_adjusted',rep(TRUE,length(base_F)),adjust_run=TRUE,rotations=TRUE)
res <- do.call(rbind,rows)
write.csv(res,file.path(out,'geneset_CYP_sensitivity.csv'),row.names=FALSE)
print(res,row.names=FALSE)
cat('Sensitivity p-values are descriptive across scenarios; each FDR uses the ten original sets.\n')
