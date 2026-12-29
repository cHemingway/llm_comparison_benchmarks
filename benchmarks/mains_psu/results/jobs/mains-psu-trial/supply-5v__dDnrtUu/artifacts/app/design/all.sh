export PYTHONPATH=$(/opt/v/bin/python -c "import shapely,os;print(os.path.dirname(os.path.dirname(shapely.__file__)))")
cd /app/design/tools; python3 ../layout/build.py && python3 ../layout/sch.py; bash ../drc.sh --schematic-parity; python3 export.py; python3 check.py
