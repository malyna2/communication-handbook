/* Cross-device progress sync. Leave both empty to switch the feature off (the Aa panel then
   shows no sync row). Fill in the Project URL and the *public* publishable key from
   Supabase → Project Settings → API; both are safe to commit as long as supabase/schema.sql
   has been applied (it locks the table down). Never put a service_role key here. */
window.SYNC_CONFIG = {
  url: "https://fhzqgofbwdhqlilblxqw.supabase.co",
  anonKey: "sb_publishable_UPr1tfPC_kyqEA-yYXfvAQ_ILEUHp0p"
};
