# ours
import protocol


class RequestHandler:
	def __init__(self, query_service):
		self.query_service = query_service
		
		self.query_mappings = {
			protocol.QUERY_AVERAGE_MOISTURE: query_service.get_average_moisture,
			protocol.QUERY_AVERAGE_WATER: query_service.get_average_water_consumption,
			protocol.QUERY_DIFF_ELECTRIC_CONSUMPTION: query_service.get_difference_electricity
		}


	# processes the request. if its being watched, it'll be handled by this instance's query_service.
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
