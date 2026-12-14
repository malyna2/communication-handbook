/* Cross-device progress sync. Both fields are empty, so the feature is off and the Aa panel shows
   no sync row. To switch it on, create a Supabase project, apply a schema like the one in
   github.com/malyna2/dotnet-handbook/blob/main/supabase/schema.sql, and fill in the Project URL
   and the *public* publishable key. Never put a service_role key here. */
window.SYNC_CONFIG = {
  url: "",
  anonKey: ""
};
