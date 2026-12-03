"""
This file contains the mappings of device metadata.

The order is `member_a.devices` -> `member_b.devices`

This metadata was used to more easily track which member owned which device.

Additionally, it allowed for us to normalize a sensor name into a more readable format.

"""


# Device UUIDs owned by MemberA.
MEMBER_A_DEVICES = {
	"cta-ocd-gr9-hdt": "smart-fridge-1",
	"83c68f72-f6ed-4384-ac0c-d0c7c0ca3ef2": "smart-fridge-2",
	"a6a-1bz-6jj-dw3": "smart-dishwasher-1"
}


# Device UUIDs owned by MemberB.
MEMBER_B_DEVICES = {
	"c1o-lt9-8ds-g97": "smart-fridge-1",
	"cdefe9d6-5ffb-49ba-b35f-95690cf6afaa": "smart-fridge-2",
	"58g-om1-03l-g0l": "smart-dishwasher-1"
}


# mappings of [arbitrary_sensor_name] -> [normalized_sensor_name]
SENSOR_MAPPINGS = {
	"Fridge_MoistureMeter": "moisture",
	"Fridge_MoistureMeter 1 9aa10389-7abe-44f8-8358-f689561b4267": "moisture",
	
	"Fridge_Ammeter": "amps",
	"Fridge_Ammeter 2 9aa10389-7abe-44f8-8358-f689561b4267": "amps",
	"ACS712 - Dishwasher_Ammeter": "amps",
	
	"Fridge_Thermistor": "temperature",
	"Fridge_Thermistor 3 9aa10389-7abe-44f8-8358-f689561b4267": "temperature",
	
	"Float Switch - Dishwasher_Water_Consumption": "water",



	"Moisture Meter - 1": "moisture",
	"Moisture Meter - 2": "moisture",
	
	"Ammeter - 1": "amps",
	"Ammeter - 1 1 c0431128-f037-45e5-9c7f-dcbe287463d3": "amps",
	"Ammeter - 2": "amps",
	
	"Thermistor - 2": "temperature",
	"Thermistor - 2 2 c0431128-f037-45e5-9c7f-dcbe287463d3": "temperature",
	
	"Water Consumption Sensor - 1": "water",
}
