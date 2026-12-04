-- SQLite-compatible example. Bind all values. The caller checks permission and starts the transaction.
UPDATE tickets
   SET owner_id = :actor_id,
       state = 'claimed'
 WHERE workspace_id = :workspace_id
   AND ticket_id = :ticket_id
   AND state = 'open'
   AND owner_id IS NULL;
