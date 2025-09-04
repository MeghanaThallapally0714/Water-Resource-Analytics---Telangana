import requests
import json
import pandas as pd
import boto3
import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def fetch_and_download_files(api_url):
    headers = {"accept": "application/json"}
    # Fetch JSON data from the API
    response = requests.get(api_url, headers=headers)
    data = json.loads(response.text)

    # Extract all downloadURL values
    download_urls = []
    for dist in data.get('distribution', []):
        url = dist.get('data', {}).get('downloadURL')
        if url:
            download_urls.append(url)
    print(download_urls)

    # Download each file
    for url in download_urls:
        filename = url.split('/')[-1]
        file_response = requests.get(url)
        if file_response.status_code == 200:
            with open(filename, 'wb') as file:
                file.write(file_response.content)
            print(f"Downloaded: {filename}")
            #upload_to_s3(filename)
            #os.remove(filename)
        else:
            print(f"Failed to download: {url} (Status code: {file_response.status_code})")

def upload_to_s3(fname):
    s3_client=boto3.client('s3')
    s3_client.upload_file(fname, 'pythonmat7654',fname)



def plot_data(filename='ground_water_level_2021_April.csv'):
    # Load data from CSV file
    data = pd.read_csv(filename)
    
    # Convert 'date' column to datetime
    data['date'] = pd.to_datetime(data['date'])
    
    # Aggregate data at mandal level (mean value)
    mandal_level = data.groupby(['district', 'mandal'])['value'].mean().reset_index()
    
    # Aggregate data at district level (mean value)
    district_level = data.groupby('district')['value'].mean().reset_index()
    
    # Plotting mandal level values
    plt.figure(figsize=(12, 6))
    sns.barplot(data=mandal_level, x='mandal', y='value', hue='district')
    plt.title('Average Value at Mandal Level')
    plt.ylabel('Average Value')
    plt.xlabel('Mandal')
    plt.savefig('mandal_level.png')

    # Plotting district level values
    plt.figure(figsize=(8, 5))
    sns.barplot(data=district_level, x='district', y='value')
    plt.title('Average Value at District Level')
    plt.ylabel('Average Value')
    plt.xlabel('District')
    plt.savefig('district_level.png')




# Example usage:
api_url = "https://data.telangana.gov.in/api/1/metastore/schemas/dataset/items/f62e63f1-1f75-4989-8cd7-39cca92c9df3?show-reference-ids=true"
fetch_and_download_files(api_url) 
plot_data()   