import requests
import json
import time
import datetime
import pytz
import os
from pathlib import Path



class ProcessAPI:
    def __init__(self, api, market):
        self.api = api
        self.market = market

    def getUrl(self):
        return f"{self.api['base_url']}?market={self.market['indicator']}&order=asc&sort=ticker&date={self.market['filedate']}"
    
    def getProcessDate(self):
        tz = pytz.timezone('America/New_York')
        return datetime.datetime.now(tz).strftime("%Y-%m-%d")
    
    def createPause(self):

        print(f"Pausing for {self.api['timeout']} seconds to respect rate limits...")
        time.sleep(self.api['timeout'])

    def getProcessTime(self):
        tz = pytz.timezone('America/New_York')
        return datetime.datetime.now(tz).strftime("%Y-%m-%d%H:%M:%S")

    def generateFileName(self,pageNo):
        tz = pytz.timezone('America/New_York')
        fileName = f"{self.market['fileName']}_{self.getProcessTime()}_{str(pageNo)}.json"
        print(f"filename before sanitization: {fileName}")
        return fileName



    def fetchData(self):
        # Build API request based on api and market configurations
        url = self.getUrl()
        pageNo = 1
        ind = True

        while ind:
            try:
                if pageNo > self.market['pageStart'] + self.market['dailyFileCount'] -1:
                    print(f"Reached daily file count limit of {self.market['dailyFileCount']} for market {self.market['name']}. Stopping.")
                    break

                if pageNo < self.market['pageStart'] -1:
                    print(f"Skipping page {pageNo} as it's before the configured start page {self.market['pageStart']}.")
                    pageNo += 1
                    continue

                print(f"Fetching page {pageNo}")
                response = requests.get(url, params={'apiKey': self.api['key'], 'limit': self.api['limit'], 'active': 'true'})
                if response.status_code != 200:
                    print(f"Error: Received status code {response.status_code}")
                    break

                json_data = response.json()

                # store the fetched page
                try:
                    self.saveData(json_data, pageNo)
                except Exception as e:
                    print(f"Failed saving page {pageNo}: {e}")

                url = json_data.get('next_url')
                pageNo += 1
                # stop if there's no next page
                if not url:
                    ind = False

                if pageNo % self.api['page_param'] == 0:
                    self.createPause()

                
        
            except Exception as e:

                ind = False
                print(f"Exception occurred: {e}")

                return self.market

        self.market['pageStart'] = pageNo
        self.market['filedate'] = self.getProcessDate()
        return self.market    



    def saveData(self, data, pageNo=1):
        """Save JSON data to a file.

        - data: JSON-serializable object (dict/list)
        - pageNo: page number used when generating filename

        Returns the path to the written file.
        """
        # Determine output directory: prefer market['output_dir'] if provided
        try:
            output_dir = self.market['output_dir']
        except Exception:
            output_dir = None

        if not output_dir:
            # default to a top-level 'data' folder in the project root
            project_root = Path(__file__).resolve().parents[2]
            output_dir = project_root / 'data'
            print(f"No output_dir specified in market config; defaulting to {output_dir}")
        else:
            output_dir = Path(output_dir)
            print(f"Using specified output_dir: {output_dir}")

        try:
            if not output_dir.exists():
                output_dir.mkdir(parents=True, exist_ok=True)
                print(f"Created output directory: {output_dir}")
            # generate filename and sanitize characters that are unsafe on Windows

            filename = self.generateFileName(pageNo)
            safe_filename = filename.replace(':', '-').replace(' ', '_').replace('-', '')


            file_path = output_dir / safe_filename
            print(f"Writing data to {file_path}")

            # Ensure data is JSON serializable and write it
            with open(file_path, 'w', encoding='utf-8') as fh:
                json.dump(data, fh, indent=2, ensure_ascii=False)

            print(f"Saved page {pageNo} to {file_path}")
            return str(file_path)
        except Exception as e:
            print(f"Error saving data: {e}")
            raise