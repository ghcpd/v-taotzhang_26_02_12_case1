import sqlglot
sql = "CREATE TABLE `foo` (`id` char(36) NOT NULL DEFAULT (uuid()), PRIMARY KEY (`id`), UNIQUE KEY `id` (`id`))"
print('SQL:', sql)
r = sqlglot.parse_one(sql, read='mysql')
print('Generated SQL:', r.to_sql())
schema = r.args['this']
print('Schema expressions types:')
for e in schema.args['expressions']:
    print(' -', type(e).__name__, e)
