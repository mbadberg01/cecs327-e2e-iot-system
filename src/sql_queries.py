""" WHEN DID THE MERGE HAPPEN?
In my database: `2026-11-29 03:58:06.217+00` is the createdAt timestamp.
That is where the first item occurred. It has a `payload` with the following 'timestamp': 1795924686

Anything from the remote DB before this is not in **my** local DB
"""


# ++++++++++++++++++++++
# +      Member A      +
# +  IoT_Data_virtual  +
# ++++++++++++++++++++++

QUERY_LOCAL_ALL_TIME = """
SELECT payload, "createdAt"
	FROM public."IoT_Data_virtual"
	ORDER BY "createdAt" DESC;
"""


QUERY_LOCAL_MONTH = """
SELECT payload, "createdAt"
	FROM public."IoT_Data_virtual"
	WHERE "createdAt" >= NOW() - INTERVAL '1 month'
	ORDER BY "createdAt" DESC;
"""


QUERY_LOCAL_24HR = """
SELECT payload, "createdAt"
	FROM public."IoT_Data_virtual"
	WHERE "createdAt" >= NOW() - INTERVAL '24 hours'
	ORDER BY "createdAt" DESC;
"""


# ++++++++++++++++++++++
# +      Member B      +
# +  IOT_Data_virtual  +
# ++++++++++++++++++++++
QUERY_REMOTE_ALL_TIME = """
SELECT payload, "createdAt"
	FROM public."IOT_Data_virtual"
	WHERE "createdAt" < '2026-11-29 03:58:06.217+00'
	ORDER BY "createdAt" DESC;
"""


QUERY_REMOTE_MONTH = """
SELECT payload, "createdAt"
	FROM public."IOT_Data_virtual"
	WHERE "createdAt" >= NOW() - INTERVAL '1 month'
		AND "createdAt" < '2026-11-29 03:58:06.217+00'
	ORDER BY "createdAt" DESC;
"""


QUERY_REMOTE_24HR = """
SELECT payload, "createdAt"
	FROM public."IOT_Data_virtual"
	WHERE "createdAt" >= NOW() - INTERVAL '24 hours'
		AND "createdAt" < '2026-11-29 03:58:06.217+00'
	ORDER BY "createdAt" DESC;
"""
