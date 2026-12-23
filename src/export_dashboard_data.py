from pathlib import Path
import shutil
import pandas as pd

def export():
    out=Path('looker_studio/datasets')
    out.mkdir(exist_ok=True,parents=True)
    answers=Path('reports/answer_table.csv')
    if not answers.exists():
        answers.write_text('number,official_question,sql,answer,interpretation,assumptions,validation\n')
    for name in 'dashboard city_profitability store_profitability hourly_profitability weekly heatmap experiment_results weekly_experiment_results customer_habit_analysis cohorts history demand_forecast forecast_weekly forecast_model_comparison data_quality_audit answer_table'.split():
        path=Path('reports',name+'.csv')
        data=pd.read_csv(path)
        assert not {'customer_id','order_id','rider_id'}.intersection(data.columns)
        assert (len(data)+1)*len(data.columns)<10000000
        shutil.copyfile(path,out/path.name)

if __name__=='__main__':
    export()
