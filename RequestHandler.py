# libraries
import json

# ours
import queries
from QueryService import QueryService


class RequestHandler:
	def __init__(self, query_service):
		self.query_service = query_service
		
		self.query_mappings = {
			queries.avgMoisture: query_service.get_average_moisture,
			queries.avgWawaConsump: query_service.get_average_water_consumption,
			queries.diffElecUse: query_service.get_difference_electricity
		}
	
	def process(self, request):
		handler  = self.query_mappings.get(request)
		
		if handler is None:
			return {
				"status": 404,
				"error": f"Unknown request '{request}'."
			}
		# OK maybe Python is epic actually
		return {
			"status": 200,
			"data": handler()
		}

