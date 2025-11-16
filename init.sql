-- Script d'initialisation de la base de données GMAO
-- Compatible MySQL et PostgreSQL (avec quelques ajustements)

-- ============================================
-- CRÉATION DES TABLES (générées par Django)
-- ============================================
-- Les tables sont créées automatiquement par Django via les migrations
-- Exécutez d'abord: python manage.py migrate

-- ============================================
-- DONNÉES INITIALES
-- ============================================

-- Utilisateurs de test (après création des tables Django)
-- Les mots de passe sont hashés avec Django (pbkdf2_sha256)
-- Pour créer les utilisateurs, utilisez: python manage.py init_data

-- ============================================
-- PIÈCES DE RECHANGE INITIALES
-- ============================================

INSERT INTO pieces (ref_fournisseur, nom, quantite_stock, quantite_seuil_min, unite, date_creation, date_modification)
VALUES
    ('PIECE-001', 'Vis M6x20', 150, 50, 'unité', NOW(), NOW()),
    ('PIECE-002', 'Roulement 6205', 25, 10, 'unité', NOW(), NOW()),
    ('PIECE-003', 'Huile ISO 46', 8, 5, 'litre', NOW(), NOW()),
    ('PIECE-004', 'Courroie trapézoïdale A50', 12, 5, 'unité', NOW(), NOW()),
    ('PIECE-005', 'Joint torique 20x2', 45, 15, 'unité', NOW(), NOW()),
    ('PIECE-006', 'Filtre à air', 8, 3, 'unité', NOW(), NOW()),
    ('PIECE-007', 'Ampoule LED 12V', 30, 10, 'unité', NOW(), NOW()),
    ('PIECE-008', 'Fusible 10A', 50, 20, 'unité', NOW(), NOW())
ON DUPLICATE KEY UPDATE nom=VALUES(nom);

-- ============================================
-- NOTES IMPORTANTES
-- ============================================

-- 1. Les utilisateurs doivent être créés via Django pour que les mots de passe
--    soient correctement hashés avec pbkdf2_sha256
--    Commande: python manage.py init_data

-- 2. Pour MySQL, utilisez: mysql -u utilisateur -p nom_base < init.sql
--    Pour PostgreSQL, utilisez: psql -U utilisateur -d nom_base -f init.sql

-- 3. Les équipements et TP seront créés via l'interface ou l'import

-- ============================================
-- VÉRIFICATION
-- ============================================

-- Vérifier les pièces créées
SELECT * FROM pieces;

-- Vérifier les utilisateurs (après init_data)
SELECT id, email, first_name, last_name, role FROM utilisateurs;

