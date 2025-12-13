class AnalyticsApp:
    def __init__(self, conn):
        self.conn = conn
        self.df_incidents = get_all_incidents(conn)
        self.df_tickets = get_all_tickets(conn)
        self.df_datasets = get_all_datasets(conn)

        # Ensure logged in
        if "logged_in" not in st.session_state or not st.session_state.logged_in:
            st.error("You must be logged in.")
            if st.button("Go to Login"):
                st.switch_page("Home.py")
            st.stop()

        # Page config
        st.set_page_config(page_title="Wave - Analytics", layout="wide", page_icon="assets/logo.png")
        st.image("assets/banner3.png", caption="banner image", use_container_width=True)
        self.run()

    def run(self):
        self.domain = st.sidebar.selectbox("Select Domain", ["Cybersecurity", "IT Operations", "Data Science"])
        if self.domain == "Cybersecurity":
            self.cybersecurity_tabs()
        elif self.domain == "IT Operations":
            self.it_operations_tabs()
        elif self.domain == "Data Science":
            self.data_science_tabs()
        self.render_logout()

    def cybersecurity_tabs(self):
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Bar Charts", "Line Charts", "Heatmaps", "Other"])
        with tab1:
            self.view_cyber_overview()
        with tab2:
            self.view_cyber_bar_charts()
        # ... remaining tabs

    def it_operations_tabs(self):
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Bar Charts", "Line Charts", "Heatmaps", "Other"])
        # Implement IT ticket charts

    def data_science_tabs(self):
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Storage", "Distribution", "Analysis", "Explorer"])
        # Implement dataset analytics

    def view_records(self, domain):
        # Put your current `view_records` code here, refactored to accept self.df_incidents / tickets / datasets

    def render_logout(self):
        st.divider()
        if st.button("Log Out"):
            st.session_state.logged_in = False
            st.success("Logged out!")
            st.switch_page("Home.py")


# Run
conn = connect_database(DB_FILE)
create_all_tables(conn)
AnalyticsApp(conn)
