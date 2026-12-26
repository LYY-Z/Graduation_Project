#!/bin/bash
# A1 smoke: 20 iterations, 512 envs, A1 env set (MSYM env minus GRAM_SIGMA_TIE, plus the two new switches), code tree gram_wfam_c. usage: smoke_train.sh <gpu>  # 运行前需自行设置：把占位符 /path/to/ws 换成自己的值
I=/path/to/ws/gram_innov; cd $I
GPU=$1; T=go2w_a1_smoke_u6
export GRAM_CLIP_FIX=1 GRAM_GRADNORM_LOG=1 GRAM_FAULT_FAMILY=1 GRAM_FF_MODE=kdead GRAM_HEAD_PEN=1 GRAM_SAVE_EVERY=10 GRAM_DEP_TRAIN=1 GRAM_PASSIVE_RAND=0.2,0.5 GRAM_PASSIVE_CORNER=0.30 GRAM_NORM_RESUME_COUNT=1
export GRAM_MIRROR_AVG=1 GRAM_ACT_RAW30=1 GRAM_SIGMA_TYPE=1
A=$(sed "s/--max_iterations 10000/--max_iterations 20/; s/--seed 1 /--seed 1 /; s/--num_envs 4096/--num_envs 512/" tmp/pp_args.txt)
bash scripts/run_wfam_c.sh $GPU $T 1 $A
