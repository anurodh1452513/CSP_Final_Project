# MaxMind GeoLite2 Database Directory

This directory stores the MaxMind GeoLite2 database files for offline IP geolocation.

## Download Instructions

1. **Sign up for a free MaxMind account**:
   <https://www.maxmind.com/en/geolite2/signup>

2. **Download GeoLite2-City database** (MMDB format):
   <https://dev.maxmind.com/geoip/geolite2-free-geolocation-data>

3. **Extract and place the file here**:
   - Extract `GeoLite2-City.mmdb`
   - Place it in this directory: `geoip_data/GeoLite2-City.mmdb`

## File Structure

```text
geoip_data/
├── GeoLite2-City.mmdb        # Main city-level database (required)
└── README.md                 # This file
```

## Usage

Once the database file is in place, DCATS will automatically use it for:

- Offline IP geolocation (no API calls needed)
- Unlimited lookups with no rate limits
- Faster response times
- Automatic fallback when online APIs fail

## Update Schedule

MaxMind updates GeoLite2 databases weekly (every Tuesday).
Download new versions periodically to keep location data accurate.

## License

GeoLite2 databases are distributed under the Creative Commons Attribution-ShareAlike 4.0 International License.
