cd /root/stance/model_organism; export HF_HUB_OFFLINE=1
(CUDA_VISIBLE_DEVICES=0 python brake.py --conds normal,brake0,brake05 --out results/brake_gpu0.json > ../logs/brake_gpu0.log 2>&1; echo "gpu0 exit $?" >> ../logs/status20) &
(CUDA_VISIBLE_DEVICES=1 python brake.py --conds brake2,random0,random2 --out results/brake_gpu1.json > ../logs/brake_gpu1.log 2>&1; echo "gpu1 exit $?" >> ../logs/status20) &
wait; echo ALL_DONE >> ../logs/status20
