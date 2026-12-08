# ours
import protocol
import time


CACHE_DURATION_SECONDS = 20


class RequestHandler:
	def __init__(self, query_service):
		self.query_service = query_service
		
		self.query_mappings = {
			protocol.QUERY_AVERAGE_MOISTURE: query_service.get_average_moisture,
			protocol.QUERY_AVERAGE_WATER: query_service.get_average_water_consumption,
			protocol.QUERY_DIFF_ELECTRIC_CONSUMPTION: query_service.get_difference_electricity
		}
		
		self.cache = {}


	def try_handle_caching(self, request, handler):
		now = time.monotonic()

		cache_info = self.cache.get(request)

		if cache_info is not None:
			expiration_time, response = cache_info

			if now < expiration_time:
				return response

		response = {
			"status": 200,
			"data": handler()
		}

		self.cache[request] = (now + CACHE_DURATION_SECONDS,
							response)

		return response


	# processes the request. if its being watched, it'll be handled by this instance's query_service.
	def process(self, request):
		handler  = self.query_mappings.get(request)
		
		if handler is None:
			return {
				"status": 404,
				"error": f"Unknown request '{request}'."
			}
		# OK maybe Python is epic actually
		return self.try_handle_caching(request, handler)
