-- Только метаданные. SQL Server 2008 R2. Выполнить отдельно на DS_person и DS_user.
-- Проверить DB_NAME() в каждом результате. sys.* относится только к текущей базе.
-- При несовпадении с базой квалифицированного объекта проверить метаданные в разрешённом контексте самой базы.
-- Справочники и Инвентаризация могут отличаться от default database подключения.
-- Не переключает базу, не читает пользовательские строки, не выполняет бизнес-процедуры.
-- Пустой результат возможен из-за ограниченной видимости метаданных.
SELECT DB_NAME() AS CurrentDatabase, compatibility_level FROM sys.databases WHERE database_id=DB_ID();
;WITH Names(n) AS (
 SELECT N'ТипыЛиц' UNION ALL SELECT N'ПраваТипыЛиц' UNION ALL SELECT N'ПраваТемыЛиц'
 UNION ALL SELECT N'vwТемыЛиц_Администрирование' UNION ALL SELECT N'vwТемыЛиц_Tree'
 UNION ALL SELECT N'vwТемыЛиц' UNION ALL SELECT N'vwКаталоги' UNION ALL SELECT N'vwТипыЛицСотрудника'
 UNION ALL SELECT N'Лица_ТипыЛиц' UNION ALL SELECT N'Каталоги' UNION ALL SELECT N'ТемыЛиц'
 UNION ALL SELECT N'sp_СотрудникиТемы' UNION ALL SELECT N'fn_Tree_ТемыЛиц_FullPath'
 UNION ALL SELECT N'Сотрудники' UNION ALL SELECT N'fn_ТекущийСотрудник' UNION ALL SELECT N'vwНастройки'
 UNION ALL SELECT N'sp_Абоненты_Поиск' UNION ALL SELECT N'fn_ReplaceRusLat' UNION ALL SELECT N'fn_SplitInts'
)
SELECT n, SCHEMA_NAME(o.schema_id) AS SchemaName,o.type_desc,o.modify_date,
 CASE WHEN s.object_id IS NOT NULL THEN PARSENAME(s.base_object_name,1) END AS SynonymTargetObject,
 CASE WHEN m.definition IS NULL THEN 0 ELSE 1 END AS CanReadModule
FROM Names LEFT JOIN sys.objects o ON o.name=n LEFT JOIN sys.synonyms s ON s.object_id=o.object_id
LEFT JOIN sys.sql_modules m ON m.object_id=o.object_id ORDER BY n,SchemaName;

SELECT SCHEMA_NAME(o.schema_id) AS SchemaName,o.name,c.column_id,c.name AS FieldName,
 TYPE_NAME(c.user_type_id) AS TypeName,c.max_length,c.precision,c.scale,c.is_nullable,c.is_identity,c.is_computed,
 d.definition AS DefaultExpression
FROM sys.objects o JOIN sys.columns c ON c.object_id=o.object_id
LEFT JOIN sys.default_constraints d ON d.object_id=c.default_object_id
WHERE o.name IN(N'ТипыЛиц',N'ПраваТипыЛиц',N'ПраваТемыЛиц',N'vwТемыЛиц_Администрирование',
 N'vwТемыЛиц_Tree',N'vwТемыЛиц',N'vwКаталоги',N'vwТипыЛицСотрудника',N'Лица_ТипыЛиц',N'vwНастройки')
 OR (o.name=N'Сотрудники' AND c.name IN(N'Состояние',N'КодСотрудника',N'Язык',N'Сотрудник',N'Employee',N'Addition',N'Дополнение',N'ФИО'))
ORDER BY o.name,c.column_id;

SELECT SCHEMA_NAME(o.schema_id) AS SchemaName,o.name,p.parameter_id,p.name AS ParamName,
 TYPE_NAME(p.user_type_id) AS TypeName,p.max_length,p.is_output
FROM sys.objects o JOIN sys.parameters p ON p.object_id=o.object_id
WHERE o.name IN(N'sp_СотрудникиТемы',N'fn_Tree_ТемыЛиц_FullPath',N'fn_ТекущийСотрудник',N'sp_Абоненты_Поиск',N'fn_ReplaceRusLat',N'fn_SplitInts')
ORDER BY o.name,p.parameter_id;

SELECT OBJECT_SCHEMA_NAME(i.object_id) AS SchemaName,OBJECT_NAME(i.object_id) AS ObjectName,
 i.name,i.is_unique,i.is_disabled,i.filter_definition,c.name AS ColumnName,ic.key_ordinal,ic.is_included_column
FROM sys.indexes i JOIN sys.index_columns ic ON i.object_id=ic.object_id AND i.index_id=ic.index_id
JOIN sys.columns c ON c.object_id=i.object_id AND c.column_id=ic.column_id
WHERE OBJECT_NAME(i.object_id) IN (N'ПраваТипыЛиц',N'ПраваТемыЛиц',N'ТипыЛиц')
ORDER BY i.object_id,i.index_id,ic.key_ordinal;

SELECT fk.name,OBJECT_NAME(fk.parent_object_id) AS SourceObject,COL_NAME(fk.parent_object_id,fc.parent_column_id) AS SourceColumn,
 OBJECT_NAME(fk.referenced_object_id) AS TargetObject,COL_NAME(fk.referenced_object_id,fc.referenced_column_id) AS TargetColumn,
 fk.delete_referential_action_desc,fk.is_disabled,fk.is_not_trusted
FROM sys.foreign_keys fk JOIN sys.foreign_key_columns fc ON fc.constraint_object_id=fk.object_id
WHERE OBJECT_NAME(fk.referenced_object_id) IN(N'ТипыЛиц',N'ПраваТипыЛиц',N'ПраваТемыЛиц')
 OR OBJECT_NAME(fk.parent_object_id) IN(N'ТипыЛиц',N'ПраваТипыЛиц',N'ПраваТемыЛиц');

SELECT OBJECT_NAME(parent_object_id) AS TableName,name,definition,is_disabled,is_not_trusted
FROM sys.check_constraints WHERE OBJECT_NAME(parent_object_id) IN(N'ТипыЛиц',N'ПраваТипыЛиц',N'ПраваТемыЛиц');
SELECT OBJECT_NAME(parent_id) AS ParentName,name,is_disabled,is_instead_of_trigger,modify_date
FROM sys.triggers WHERE OBJECT_NAME(parent_id) IN(N'ТипыЛиц',N'ПраваТипыЛиц',N'ПраваТемыЛиц',N'vwНастройки');
SELECT OBJECT_SCHEMA_NAME(referencing_id) AS SchemaName,OBJECT_NAME(referencing_id) AS ModuleName,referenced_entity_name
FROM sys.sql_expression_dependencies WHERE OBJECT_NAME(referencing_id) IN(N'sp_СотрудникиТемы',N'vwКаталоги',
 N'vwТемыЛиц_Администрирование',N'vwТемыЛиц_Tree',N'vwТемыЛиц',N'vwТипыЛицСотрудника',N'ПраваТемыЛиц',N'ПраваТипыЛиц')
 OR referenced_entity_name IN(N'ПраваТипыЛиц',N'ПраваТемыЛиц',N'ТипыЛиц')
ORDER BY SchemaName,ModuleName;
