from library.configprocess.config import ConfigOperation
from library.processapi.apiprocess import ProcessAPI
from multiprocessing import Pool
from typing import Iterable
from datetime import datetime
import pytz
import pathlib



def runProcess(api, market):
    """Run ProcessAPI.fetchData for a single market."""
    try:
        process = ProcessAPI(api, market)
        return process.fetchData() 

    except Exception as e:
        print(f"Error processing market {market.get('name', 'unknown')}: {e}")
        raise e



def _ensure_markets(markets) -> Iterable:
    # If config returns a single market dict, wrap it in a list for iteration
    if markets is None:
        return []
    if isinstance(markets, dict):
        return [markets]
    return markets


if __name__ == "__main__":

    # get current working directory
    cwd = pathlib.Path(__file__).resolve().parents[0]
    conf = ConfigOperation(rf'{cwd}\configuration\config.yml')
    api = conf.getApi()
    markets = _ensure_markets(conf.getMarket())

    if not markets:
        print("No markets configured; exiting.")
    else:
        # prepare (api, market) tuples for starmap
        try: 
            args = [(api, m) for m in markets]
            # choose number of processes (set to len(markets) or adjust)
            processes = api['processes']
            with Pool(processes=processes) as p:
                # use starmap to pass multiple args to runProcess
                result_market = p.starmap(runProcess, args)

            print(f"ETL process completed. Results:  {result_market}")

            # Backup current config before updating
            conf.setBackupConfig()

            # Update config with new market states
            conf.setConfig(result_market)
            
            print("Configuration updated successfully.")
        
        except Exception as e:
            print(f"ETL process failed: {e}")
            raise e
        