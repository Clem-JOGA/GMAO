#!/bin/bash
# Script de sauvegarde de la base de données GMAO

# Configuration
BACKUP_DIR="./backups"
DATE=$(date +%Y%m%d_%H%M%S)
DB_TYPE="${1:-sqlite}"  # sqlite, mysql, postgresql

mkdir -p "$BACKUP_DIR"

case $DB_TYPE in
    sqlite)
        if [ -f "db.sqlite3" ]; then
            cp db.sqlite3 "$BACKUP_DIR/gmao_${DATE}.sqlite3"
            echo "✓ Sauvegarde SQLite créée: $BACKUP_DIR/gmao_${DATE}.sqlite3"
        else
            echo "✗ Fichier db.sqlite3 non trouvé"
        fi
        ;;
    mysql)
        DB_NAME="${DB_NAME:-gmao_db}"
        DB_USER="${DB_USER:-gmao_user}"
        mysqldump -u "$DB_USER" -p "$DB_NAME" > "$BACKUP_DIR/gmao_${DATE}.sql"
        echo "✓ Sauvegarde MySQL créée: $BACKUP_DIR/gmao_${DATE}.sql"
        ;;
    postgresql)
        DB_NAME="${DB_NAME:-gmao_db}"
        DB_USER="${DB_USER:-gmao_user}"
        pg_dump -U "$DB_USER" "$DB_NAME" > "$BACKUP_DIR/gmao_${DATE}.sql"
        echo "✓ Sauvegarde PostgreSQL créée: $BACKUP_DIR/gmao_${DATE}.sql"
        ;;
    *)
        echo "Usage: $0 [sqlite|mysql|postgresql]"
        exit 1
        ;;
esac

# Garder seulement les 10 dernières sauvegardes
cd "$BACKUP_DIR"
ls -t | tail -n +11 | xargs -r rm
echo "✓ Nettoyage des anciennes sauvegardes effectué"

