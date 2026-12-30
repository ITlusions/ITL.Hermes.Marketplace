# PC hardware prices in the Netherlands

## Installed hardware (Windows)

From git-bash, run `powershell -NoProfile -Command "Get-CimInstance ..."` for `Win32_BaseBoard`, `Win32_Processor`, `Win32_PhysicalMemory` and `Win32_PhysicalMemoryArray`. `PartNumber` for memory can be truncated (it omits the variant letters), so have the user check the module sticker before buying a matching kit.

## Sources

| Source | Use | Note |
|---|---|---|
| `tweakers.net/pricewatch/<id>/<slug>.html` | All shops for one SKU | Find the URL with `web_search` on the part number; the pricewatch keyword-search URL yields no product list |
| `pcprijzen.nl/geheugen/ddr5-<size>gb` | Cheapest per capacity | Shows its update date; covers only a few shops, so cross-check Tweakers |
| `pcbuildmate.nl/product/<slug>/` | Per-kit shops, stock, price history (low, 90-day average) | Lowest listed price may be out of stock |

Some shop sites (Megekko search, Informatique) block automated visits; take their prices from the aggregators.

## AM5 memory limits

- Ryzen 9000 official speed: DDR5-5600 with two DIMMs, DDR5-3600 with four. Four modules often run faster than rated but keeping 6000 is not to be counted on.
- For more capacity, prefer two larger modules over four. Check the board's memory support list and update the BIOS.
- Speeds above the CPU rating need EXPO and are an overclock AMD does not guarantee.
- Large-capacity kits at 6000 carry a steep premium over 5600; show both prices.
