# Base de données GMAO

## Structure

Ce dossier contient les fichiers SQL et la documentation pour la base de données.

## Fichiers

- `schema.sql` : Description de la structure des tables
- `init.sql` : Script SQL pour insérer les données initiales
- `README.md` : Ce fichier

## Initialisation

### Méthode 1 : Via Django (Recommandé)

```bash
cd backend
python manage.py makemigrations
python manage.py migrate
python manage.py init_data
```

Cette méthode est recommandée car :
- Les mots de passe sont correctement hashés
- Les relations sont correctement créées
- Compatible avec tous les SGBD supportés par Django

### Méthode 2 : Via SQL direct

**MySQL :**
```bash
mysql -u utilisateur -p nom_base < database/init.sql
```

**PostgreSQL :**
```bash
psql -U utilisateur -d nom_base -f database/init.sql
```

⚠️ **Note** : Les utilisateurs doivent être créés via Django pour que les mots de passe soient correctement hashés.

## Base de données supportées

- **SQLite** (développement) : `db.sqlite3`
- **MySQL** (production) : Via `mysqlclient`
- **PostgreSQL** (production) : Via `psycopg2-binary`

## Configuration

La configuration de la base de données se fait dans `gmao/settings.py` :

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',  # ou mysql, postgresql
        'NAME': BASE_DIR / 'db.sqlite3',
        # ... autres paramètres
    }
}
```

## Sauvegarde

### SQLite
```bash
cp db.sqlite3 backup_$(date +%Y%m%d).sqlite3
```

### MySQL
```bash
mysqldump -u utilisateur -p nom_base > backup_$(date +%Y%m%d).sql
```

### PostgreSQL
```bash
pg_dump -U utilisateur nom_base > backup_$(date +%Y%m%d).sql
```

## Restauration

### MySQL
```bash
mysql -u utilisateur -p nom_base < backup_YYYYMMDD.sql
```

### PostgreSQL
```bash
psql -U utilisateur -d nom_base < backup_YYYYMMDD.sql
```

## Migration vers un autre SGBD

1. Exporter les données :
```bash
python manage.py dumpdata > data.json
```

2. Changer la configuration dans `settings.py`

3. Créer les nouvelles tables :
```bash
python manage.py migrate
```

4. Importer les données :
```bash
python manage.py loaddata data.json
```

