#!/bin/bash
# Script pour lancer le coverage complet
cd /home/sacha/Public/test/fucknroses16
python3 -m pytest main/tests/ payments/tests/ --cov=main --cov=payments --cov-report=term --cov-report=html --tb=no -q > coverage_output.txt 2>&1
echo "Coverage terminé! Résultats dans coverage_output.txt"
tail -100 coverage_output.txt | grep -B 20 "TOTAL"

