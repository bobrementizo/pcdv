.PHONY: run migrations migrate superuser shell test

run:
	python manage.py runserver --settings=config.settings.local

migrations:
	python manage.py makemigrations members groups --settings=config.settings.local

migrate:
	python manage.py migrate --settings=config.settings.local

superuser:
	python manage.py createsuperuser --settings=config.settings.local

shell:
	python manage.py shell --settings=config.settings.local

test:
	python manage.py test --settings=config.settings.local
