/* Where the visitor is, for both pages. Nothing here is sent anywhere.
   HERE.guess()   the city to open on, from the device's time zone; asks nothing
   HERE.canAsk    whether the browser can be asked for the real location (needs https)
   HERE.locate()  asks the browser, and gives the nearest city */
window.HERE = (() => {
  /* The city for each time zone, old zone names included. A zone with listed cities opens on
     its best known one. Any other opens on the nearest city, counting each hour its clock differs
     as 1,500 km, so that the page's clock agrees with the visitor's own wherever it can.
     Worked out from the places in the tz database (zone.tab). Adding a city to cities.js may
     mean moving zones to it here. */
  const ZONES = {
    london: `Europe/Belfast Europe/Guernsey Europe/Jersey Europe/London GB GB-Eire`,
    edinburgh: `Atlantic/Faeroe Atlantic/Faroe`,
    dublin: `Eire Europe/Dublin Europe/Isle_of_Man`,
    reykjavik: `America/Danmarkshavn Atlantic/Reykjavik Iceland`,
    lisbon: `Africa/Banjul Africa/Dakar Africa/Nouakchott Atlantic/Azores Atlantic/Canary
      Atlantic/Cape_Verde Atlantic/Madeira Europe/Lisbon Portugal WET`,
    madrid: `Africa/Ceuta Europe/Gibraltar Europe/Madrid`,
    barcelona: `Europe/Andorra`,
    paris: `Europe/Paris`,
    amsterdam: `Europe/Amsterdam`,
    brussels: `CET Europe/Brussels Europe/Luxembourg MET`,
    berlin: `Atlantic/Jan_Mayen Europe/Berlin`,
    zurich: `Europe/Busingen Europe/Monaco Europe/Vaduz Europe/Zurich`,
    rome: `Africa/Tripoli Africa/Tunis Europe/Malta Europe/Podgorica Europe/Rome Europe/San_Marino
      Europe/Skopje Europe/Tirane Europe/Vatican Libya`,
    vienna: `Europe/Belgrade Europe/Bratislava Europe/Budapest Europe/Ljubljana Europe/Sarajevo
      Europe/Vienna Europe/Zagreb`,
    copenhagen: `Europe/Copenhagen`,
    oslo: `Europe/Oslo`,
    stockholm: `Europe/Stockholm`,
    helsinki: `Europe/Helsinki Europe/Kiev Europe/Kyiv Europe/Mariehamn Europe/Riga Europe/Tallinn
      Europe/Uzhgorod Europe/Vilnius Europe/Zaporozhye`,
    warsaw: `Europe/Kaliningrad Europe/Warsaw Poland`,
    prague: `Europe/Prague`,
    athens: `EET Europe/Athens Europe/Bucharest Europe/Chisinau Europe/Sofia Europe/Tiraspol`,
    istanbul: `Asia/Istanbul Europe/Istanbul Europe/Simferopol Turkey`,
    moscow: `Europe/Kirov Europe/Minsk Europe/Moscow Europe/Samara Europe/Saratov Europe/Ulyanovsk
      Europe/Volgograd W-SU`,
    cairo: `Africa/Cairo Africa/Khartoum Egypt`,
    lagos: `Africa/Abidjan Africa/Accra Africa/Bamako Africa/Bangui Africa/Bissau Africa/Brazzaville
      Africa/Conakry Africa/Douala Africa/Freetown Africa/Kinshasa Africa/Lagos
      Africa/Libreville Africa/Lome Africa/Luanda Africa/Malabo Africa/Monrovia Africa/Ndjamena
      Africa/Niamey Africa/Ouagadougou Africa/Porto-Novo Africa/Sao_Tome Africa/Timbuktu
      Atlantic/St_Helena`,
    nairobi: `Africa/Addis_Ababa Africa/Bujumbura Africa/Dar_es_Salaam Africa/Juba
      Africa/Kampala Africa/Kigali Africa/Mogadishu Africa/Nairobi Indian/Antananarivo
      Indian/Comoro Indian/Mauritius Indian/Mayotte Indian/Reunion`,
    johannesburg: `Africa/Blantyre Africa/Gaborone Africa/Harare Africa/Johannesburg Africa/Lubumbashi
      Africa/Lusaka Africa/Maputo Africa/Maseru Africa/Mbabane Africa/Windhoek`,
    capetown: `Antarctica/Mawson Antarctica/Syowa Antarctica/Troll`,
    casablanca: `Africa/Algiers Africa/Casablanca Africa/El_Aaiun`,
    dubai: `Asia/Baku Asia/Dubai Asia/Muscat Asia/Tbilisi Asia/Tehran Asia/Yerevan Europe/Astrakhan
      Indian/Mahe Iran`,
    riyadh: `Africa/Asmara Africa/Asmera Africa/Djibouti Asia/Aden Asia/Baghdad Asia/Bahrain Asia/Kuwait Asia/Qatar
      Asia/Riyadh`,
    telaviv: `Asia/Amman Asia/Beirut Asia/Damascus Asia/Famagusta Asia/Gaza Asia/Hebron Asia/Jerusalem
      Asia/Nicosia Asia/Tel_Aviv Europe/Nicosia Israel`,
    karachi: `Asia/Almaty Asia/Aqtau Asia/Aqtobe Asia/Ashgabat Asia/Ashkhabad Asia/Atyrau Asia/Dushanbe
      Asia/Kabul Asia/Karachi Asia/Oral Asia/Qostanay Asia/Qyzylorda Asia/Samarkand
      Asia/Tashkent Asia/Yekaterinburg`,
    delhi: `Asia/Calcutta Asia/Kolkata`,
    bengaluru: `Asia/Colombo Indian/Chagos Indian/Kerguelen Indian/Maldives`,
    kathmandu: `Asia/Bishkek Asia/Kashgar Asia/Kathmandu Asia/Katmandu Asia/Omsk Asia/Urumqi`,
    dhaka: `Asia/Dacca Asia/Dhaka Asia/Thimbu Asia/Thimphu`,
    bangkok: `Asia/Bangkok Asia/Ho_Chi_Minh Asia/Phnom_Penh Asia/Rangoon Asia/Saigon Asia/Vientiane
      Asia/Yangon`,
    singapore: `Asia/Kuching Asia/Makassar Asia/Singapore Asia/Ujung_Pandang Singapore`,
    kualalumpur: `Asia/Kuala_Lumpur`,
    jakarta: `Asia/Jakarta Asia/Pontianak Indian/Christmas Indian/Cocos`,
    manila: `Asia/Brunei Asia/Dili Asia/Manila Pacific/Palau`,
    hongkong: `Asia/Hong_Kong Asia/Macao Asia/Macau Hongkong`,
    shanghai: `Asia/Chongqing Asia/Chungking Asia/Harbin Asia/Shanghai PRC`,
    beijing: `Asia/Barnaul Asia/Choibalsan Asia/Hovd Asia/Irkutsk Asia/Krasnoyarsk Asia/Novokuznetsk
      Asia/Novosibirsk Asia/Tomsk Asia/Ulaanbaatar Asia/Ulan_Bator`,
    taipei: `Asia/Taipei ROC`,
    seoul: `Asia/Chita Asia/Pyongyang Asia/Seoul Asia/Vladivostok ROK`,
    tokyo: `Asia/Jayapura Asia/Tokyo Japan Pacific/Guam Pacific/Saipan`,
    sapporo: `Asia/Anadyr Asia/Kamchatka Asia/Khandyga Asia/Magadan Asia/Sakhalin Asia/Srednekolymsk
      Asia/Ust-Nera Asia/Yakutsk`,
    perth: `Antarctica/Casey Antarctica/Davis Antarctica/Vostok Australia/Eucla Australia/Perth
      Australia/West`,
    adelaide: `Australia/Adelaide Australia/Broken_Hill Australia/Darwin Australia/North Australia/South
      Australia/Yancowinna`,
    melbourne: `Antarctica/DumontDUrville Antarctica/Macquarie Australia/Currie Australia/Hobart
      Australia/Melbourne Australia/Tasmania Australia/Victoria`,
    sydney: `Australia/ACT Australia/Canberra Australia/LHI Australia/Lord_Howe Australia/NSW
      Australia/Sydney Pacific/Bougainville Pacific/Efate Pacific/Guadalcanal Pacific/Kosrae
      Pacific/Noumea Pacific/Pohnpei Pacific/Ponape`,
    brisbane: `Australia/Brisbane Australia/Lindeman Australia/Queensland Pacific/Chuuk
      Pacific/Port_Moresby Pacific/Truk Pacific/Yap`,
    auckland: `Antarctica/South_Pole Kwajalein NZ NZ-CHAT Pacific/Apia Pacific/Auckland Pacific/Chatham
      Pacific/Enderbury Pacific/Fakaofo Pacific/Fiji Pacific/Funafuti Pacific/Kanton
      Pacific/Kiritimati Pacific/Kwajalein Pacific/Majuro Pacific/Nauru Pacific/Norfolk
      Pacific/Tarawa Pacific/Tongatapu Pacific/Wake Pacific/Wallis`,
    honolulu: `HST Pacific/Gambier Pacific/Honolulu Pacific/Johnston Pacific/Marquesas Pacific/Midway
      Pacific/Niue Pacific/Pago_Pago Pacific/Rarotonga Pacific/Samoa Pacific/Tahiti US/Hawaii
      US/Samoa`,
    anchorage: `America/Adak America/Anchorage America/Atka America/Juneau America/Metlakatla America/Nome
      America/Sitka America/Yakutat US/Alaska US/Aleutian`,
    vancouver: `America/Dawson America/Dawson_Creek America/Fort_Nelson America/Vancouver
      America/Whitehorse Canada/Pacific Canada/Yukon`,
    seattle: `America/Creston`,
    losangeles: `America/Ensenada America/Los_Angeles America/Santa_Isabel America/Tijuana Mexico/BajaNorte
      Pacific/Pitcairn US/Pacific`,
    denver: `America/Boise America/Cambridge_Bay America/Ciudad_Juarez America/Denver America/Edmonton
      America/Inuvik America/Regina America/Shiprock America/Swift_Current America/Yellowknife
      Canada/Mountain Canada/Saskatchewan Navajo US/Mountain`,
    phoenix: `America/Hermosillo America/Mazatlan America/Phoenix MST Mexico/BajaSur US/Arizona`,
    mexicocity: `America/Bahia_Banderas America/Belize America/Chihuahua America/Costa_Rica
      America/El_Salvador America/Guatemala America/Managua America/Merida America/Mexico_City
      America/Monterrey America/Tegucigalpa Mexico/General Pacific/Galapagos`,
    chicago: `America/Atikokan America/Chicago America/Indiana/Knox America/Indiana/Tell_City
      America/Knox_IN America/Menominee America/North_Dakota/Beulah America/North_Dakota/Center
      America/North_Dakota/New_Salem America/Rainy_River America/Rankin_Inlet America/Resolute
      America/Winnipeg Canada/Central US/Central US/Indiana-Starke`,
    houston: `America/Matamoros America/Ojinaga`,
    toronto: `America/Detroit America/Fort_Wayne America/Indiana/Indianapolis America/Indiana/Marengo
      America/Indiana/Petersburg America/Indiana/Vevay America/Indiana/Vincennes
      America/Indiana/Winamac America/Indianapolis America/Iqaluit America/Kentucky/Louisville
      America/Kentucky/Monticello America/Louisville America/Montreal America/Nipigon
      America/Pangnirtung America/Thunder_Bay America/Toronto Canada/Eastern US/East-Indiana
      US/Michigan`,
    newyork: `America/Blanc-Sablon America/Glace_Bay America/Goose_Bay America/Halifax America/Moncton
      America/New_York Atlantic/Bermuda Canada/Atlantic US/Eastern`,
    miami: `America/Anguilla America/Antigua America/Barbados America/Cancun America/Cayman
      America/Dominica America/Grand_Turk America/Guadeloupe America/Havana
      America/Lower_Princes America/Marigot America/Martinique America/Montserrat America/Nassau
      America/Port-au-Prince America/Puerto_Rico America/Santo_Domingo America/St_Barthelemy
      America/St_Kitts America/St_Lucia America/St_Thomas America/St_Vincent America/Tortola
      America/Virgin Cuba`,
    bogota: `America/Aruba America/Boa_Vista America/Bogota America/Caracas America/Coral_Harbour
      America/Curacao America/Grenada America/Guayaquil America/Guyana America/Jamaica
      America/Kralendijk America/Manaus America/Panama America/Port_of_Spain Brazil/West EST
      Jamaica`,
    lima: `America/Eirunepe America/La_Paz America/Lima America/Porto_Acre America/Porto_Velho
      America/Rio_Branco Brazil/Acre Chile/EasterIsland Pacific/Easter`,
    santiago: `America/Argentina/Mendoza America/Mendoza America/Santiago Chile/Continental`,
    buenosaires: `America/Argentina/Buenos_Aires America/Argentina/Catamarca
      America/Argentina/ComodRivadavia America/Argentina/Cordoba America/Argentina/Jujuy
      America/Argentina/La_Rioja America/Argentina/Salta America/Argentina/San_Juan
      America/Argentina/San_Luis America/Argentina/Tucuman America/Asuncion America/Buenos_Aires
      America/Catamarca America/Cordoba America/Jujuy America/Montevideo America/Rosario`,
    saopaulo: `America/Araguaina America/Campo_Grande America/Cayenne America/Cuiaba America/Paramaribo
      America/Santarem America/Sao_Paulo Brazil/East`,
    rio: `America/Bahia America/Belem America/Fortaleza America/Maceio America/Noronha
      America/Recife Brazil/DeNoronha`,
    ushuaia: `America/Argentina/Rio_Gallegos America/Argentina/Ushuaia America/Coyhaique
      America/Punta_Arenas Antarctica/Palmer Antarctica/Rothera Atlantic/South_Georgia
      Atlantic/Stanley`,
    nuuk: `America/Godthab America/Miquelon America/Nuuk America/Scoresbysund America/St_Johns
      America/Thule Canada/Newfoundland`,
    longyearbyen: `Arctic/Longyearbyen`,
    mcmurdo: `Antarctica/McMurdo`,
  };
  const city = (id) => window.CITIES.find((c) => c.id === id);

  function guess() {
    let zone = "";
    try { zone = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch { /* unknown */ }
    for (const id in ZONES) if (ZONES[id].split(/\s+/).includes(zone) && city(id)) return id;
    return "london";
  }

  function nearest(lat, lon) {
    const r = Math.PI / 180;
    const cosine = (c) => Math.sin(lat * r) * Math.sin(c.lat * r) + Math.cos(lat * r) * Math.cos(c.lat * r) * Math.cos((lon - c.lon) * r);
    return window.CITIES.reduce((a, c) => (cosine(c) > cosine(a) ? c : a));
  }

  const canAsk = !!(window.isSecureContext && navigator.geolocation);
  const locate = () => new Promise((done, fail) => navigator.geolocation.getCurrentPosition(
    (p) => done(nearest(p.coords.latitude, p.coords.longitude)),
    (e) => fail(new Error(e.code === 1 ? "Location is turned off for this page" : "Your location could not be found")),
    { maximumAge: 600000, timeout: 15000 },
  ));

  /** Makes a city the main place. While the list is only the guess, it replaces the guess. */
  function put(locs, c, guessed) {
    return [c, ...(guessed ? [] : locs.filter((l) => l.id !== c.id))].slice(0, 3);
  }
  return { guess, nearest, canAsk, locate, put };
})();
