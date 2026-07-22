from requests import post, get
from uuid import uuid4

from asyncio import sleep
from pandas import DataFrame as df

CAT_LIST = 'https://api.fakeyou.com/category/list/tts'
TTS_LIST = 'https://api.fakeyou.com/tts/list'

TTS_REQUEST = 'https://api.fakeyou.com/tts/inference'
REQUEST_STATUS = 'https://api.fakeyou.com/tts/job/{}' # format with "inference_job_token" from TTS_REQUEST
LOOKUP_FILE = 'https://storage.googleapis.com/vocodes-public{}' # format with "maybe_public_bucket_wav_audio_path" from REQUEST_STATUS

VOICES, VOICES_CATE = None, None

class FakeYou:
	def __init__(self, voice, text):
		"""
		voice: Model Token
		text: Text for the model to read out
		"""
		self.voice = voice
		self.text = text
		self.status = 'Waiting to start'
		self.job_token = None
		self.url = None

	def generate(self):
		data = {
			"tts_model_token": self.voice,
			"uuid_idempotency_token": str(uuid4()),
			"inference_text": self.text
		}

		request = post(TTS_REQUEST, json=data)

		if not request.ok: self.status = 'dead'; return
		self.job_token = request.json()['inference_job_token']

	
	async def poll_job(self, retry=False):
		status = get(REQUEST_STATUS.format(self.job_token))
	
		if not status.ok: self.status = 'dead'; return
		status = status.json()

		# Keep checking the status until it either succeeds or fails
		self.status = status['state']['status']
		if self.status == 'complete_success':
			self.url = LOOKUP_FILE.format(status['state']['maybe_public_bucket_wav_audio_path'])
			return
			
		if retry and self.status in ['started', 'pending', 'attempt_failed']:
			await sleep(1)
			print(self.status)
			await self.poll_job(retry)


def getModels():
	list = get(TTS_LIST)
	if not list.ok: return
	
	models = list.json()['models']

	data = []
	for _id, model in enumerate(models):
		data.append({
			'token': model['model_token'],
			'title': model['title'],
			'language': model['ietf_language_tag'],
			'category': model['category_tokens'][0] if model['category_tokens'] else None,
			'id': str(_id)
		})

	global VOICES
	VOICES = df(data)
	

def getCategories():
	cat_list = get(CAT_LIST)
	if not cat_list.ok: return

	categories = cat_list.json()['categories']

	data = []
	for category in categories:
		data.append({
			'token': category['category_token'],
			'name': category['name'],
		})

	global VOICES_CATE
	VOICES_CATE = df(data)
	

def _filter(df, key, value):
	return df.loc[lambda x: x[key] == value]
	
getModels(); getCategories()