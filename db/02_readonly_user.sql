-- The MCP server connects as a read-only user: it can look up orders but never change them.
CREATE USER 'agent_reader'@'%' IDENTIFIED BY 'reader_pass';
GRANT SELECT ON shop.orders TO 'agent_reader'@'%';
FLUSH PRIVILEGES;
