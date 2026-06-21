import json
import requests 
from geopy import distance
import folium
from dotenv import load_dotenv
import os


def read_json():
    with open('charging_stations_by.json', 'r', encoding='utf-8') as file:
        return json.load(file)


def get_coordinates(apikey, address):
    url = "https://geocode-maps.yandex.ru/1.x"
    params = {
        "geocode": address,
        "apikey": apikey,
        "format": "json"
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    geo_objects = response.json()['response']['GeoObjectCollection']['featureMember']
    
    if not geo_objects:
        return None
    
    location = geo_objects[0]['GeoObject']['Point']['pos']
    longitude, latitude = location.split(" ")

    return latitude, longitude


def get_list_stations(stations, latitude, longitude):
    stations_list = []
    for station in stations:
        station_name = station['name']
        station_latitude = station['latitude']
        station_longitude = station['longitude']
        dist = distance.distance((latitude, longitude), (station_latitude, station_longitude)).km
        stations_list.append(
            {
                'title':station_name,
                'distance':dist,
                'latitude':station_latitude,
                'longitude':station_longitude,
            }
    
        )
    return stations_list
    


def sort_stations(stations_list):
    return sorted(stations_list, key=lambda x: x ['distance'])


def limit_stations(stations_list):
    return stations_list[:15]


def map_generated(lim_stations, latitude, longitude):
    m = folium.Map(location=(latitude, longitude))
    for station in lim_stations:
        folium.Marker(
        location=[station['latitude'], station['longitude']], tooltip='Click me!', popup=station['title'], icon=folium.Icon(color='blue'),).add_to(m)
    m.save("index.html")
    


def main():
    load_dotenv()
    yandex_api = os.getenv("yandex_api")
    stations = read_json()

    user_location = input("Где вы находитесь: ").strip()
    latitude, longitude = get_coordinates(yandex_api, user_location)
    stations_list = get_list_stations(stations, latitude, longitude)
    sort = sort_stations(stations_list)
    lim_stations = limit_stations(sort)
    map_generated(lim_stations, latitude, longitude)

    
    # print(distance.distance((latitude, longitude), (stations[0]['latitude'], stations[0]['longitude'])).km)


if __name__ == '__main__':  
    main()