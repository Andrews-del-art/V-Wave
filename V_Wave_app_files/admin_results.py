from kivymd_extensions.akivymd.uix.charts import AKBarChart
from kivy.uix.screenmanager import Screen
from kivymd.app import MDApp
from voting_database import ManageVoting as mv
from launch_manager import LaunchUtilities as L
from database.admin_db import manage_database
from kivymd.uix.menu import MDDropdownMenu
from kivy.properties import StringProperty, ListProperty

class ResultsScreen(Screen):
    current_category = StringProperty()
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.votingDB = None
        self.categories = None
        self.index_categories = {}
        self.db_initialized = False
        
    def validate_chart_data(self, x_values, y_values):
        """
        Validate chart data to prevent ZeroDivisionError
        Returns tuple: (is_valid, processed_x_values, processed_y_values)
        """
        if not x_values or not y_values:
            return False, [1], [1]
        
        # Convert to numeric values
        try:
            numeric_x = [float(x) for x in x_values]
            numeric_y = [float(y) for y in y_values]
        except (ValueError, TypeError):
            return False, [1], [1]
        
        # Check if all values are the same (causes division by zero)
        if len(set(numeric_x)) <= 1 and len(set(numeric_y)) <= 1:
            # Add slight variation to prevent division by zero
            if len(numeric_x) > 1:
                for i in range(1, len(numeric_x)):
                    numeric_x[i] += i * 0.1
                    numeric_y[i] += i * 0.1
            else:
                # If only one value, create a simple chart
                numeric_x = [numeric_x[0], numeric_x[0] + 1]
                numeric_y = [numeric_y[0], numeric_y[0] + 1]
        
        return True, numeric_x, numeric_y
        
    def on_pre_enter(self):
        """Called when the screen is about to be displayed"""
        if not self.db_initialized:
            self.initialize_database()
        
        # Load data for the first category automatically
        self.load_initial_data()
    
    def load_initial_data(self):
        """Load data for the first available category"""
        print("=== LOADING INITIAL DATA ===")
        self.debug_database_connection()
        
        if self.categories and len(self.categories) > 0:
            first_category = self.categories[0]
            self.current_category = first_category
            self.process_categories(first_category)
            print(f"Loading initial data for category: {first_category}")
        else:
            print("No categories available to load data")
            print("Testing with sample data instead...")
            self.test_with_sample_data()
            
    def on_enter(self):
        """Called when the screen becomes active"""
        # Additional safety check - ensure chart always has data
        try:
            bar_chart = self.ids.barchart
            if not bar_chart.x_values or len(bar_chart.x_values) == 0:
                print("Chart is empty on enter, setting placeholder data")
                self.show_placeholder_data()
        except Exception as e:
            print(f"Error in on_enter: {e}")
    
    def initialize_database(self):
        try:
            app = MDApp.get_running_app()
            if hasattr(app, 'sm'):
                portal_screen = app.sm.get_screen('portal')
                self.db = manage_database(portal_screen.db)
                self.votingDB = mv(self.db)
                self.db_initialized = True
                # Get categories after database is initialized
                self.get_categories()
                print("Database initialized successfully")
            else:
                print("App screen manager not ready yet")
        except Exception as e:
            print(f"Error initializing database: {e}")
        
    def get_categories(self):
        if self.votingDB and hasattr(self.votingDB, 'return_categories'):
            self.categories = self.votingDB.return_categories()
            print(f"Categories loaded: {self.categories}")  # Debug print
            
    def open_dropdown(self, caller_widget):
        # Initialize database if not already done
        if not self.db_initialized:
            self.initialize_database()
            
        dropdown_items = []
        if self.categories:
            for cat in self.categories:
                item = {
                    'text': cat,
                    'viewclass': 'OneLineListItem',
                    'on_release': lambda x=cat: self.select_category(x)
                }
                dropdown_items.append(item)
        else:
            dropdown_items = [{
                'text': 'No categories',
                'viewclass': 'OneLineListItem',
                'on_release': lambda: None
            }]
                   
        # Fix for deprecated width_mult - use width instead
        self.dropdownmenu = MDDropdownMenu(
            items=dropdown_items,
            width="200dp",  # Changed from width_mult=4
            caller=caller_widget
        )
        self.dropdownmenu.open()
    
    def switch_screen(self):
        app = MDApp.get_running_app()
        app.switch_tab('portal','right')
    def select_category(self, cat):
        if hasattr(self, 'dropdownmenu'):
            self.current_category = cat
            self.dropdownmenu.dismiss()
            self.process_categories(cat)
            
    def process_categories(self, cat):
        if cat and self.votingDB and hasattr(self.votingDB, 'get_label_and_value_in_cat'):
            self.data = self.votingDB.get_label_and_value_in_cat(cat)
            print(f"Data for category {cat}: {self.data}")  # Debug print
            self.make_labels_and_values(self.data)
            
    def make_labels_and_values(self, data):
        if isinstance(data, list) and data:  # Check if data is not empty
            print(f"Processing data: {data}")
            labels = []
            values = []
            y_positions = []
            
            for i, item in enumerate(data):
                if len(item) >= 2:  # Make sure item has at least 2 elements
                    labels.append(str(item[0]))  # Ensure string
                    values.append(float(item[1]) if item[1] is not None else 0)  # Ensure numeric
                    y_positions.append(i + 1)
            
            print(f"Labels: {labels}, Values: {values}, Y positions: {y_positions}")
            
            if labels and values:
                self.makeBarChart(labels, values, y_positions)
            else:
                print("No valid data to create chart")
                self.show_placeholder_data()
        else:
            print("No data received, showing placeholder")
            self.show_placeholder_data()
                
    def makeBarChart(self, labels, x_values, y_values):
        """Create bar chart with proper error handling"""
        try:
            # Access the bar chart widget
            bar_chart = self.ids.barchart
            
            # Validate and process data
            is_valid, processed_x, processed_y = self.validate_chart_data(x_values, y_values)
            
            if not is_valid:
                print("Invalid chart data, using safe defaults")
                processed_x = [1, 2, 3]
                processed_y = [1, 2, 3]
                labels = ["No Data", "Available", "Yet"]
            
            # Ensure we have the same number of labels as data points
            if len(labels) != len(processed_x):
                if len(labels) > len(processed_x):
                    labels = labels[:len(processed_x)]
                else:
                    # Pad labels if we have more data than labels
                    while len(labels) < len(processed_x):
                        labels.append(f"Item {len(labels) + 1}")
            
            print(f"Final chart data - X: {processed_x}, Y: {processed_y}, Labels: {labels}")
            
            # Update chart with validated data
            bar_chart.x_values = processed_x
            bar_chart.y_values = processed_y
            bar_chart.x_labels = labels
            
            print("Chart updated successfully")
            
        except Exception as e:
            print(f"Error creating chart: {e}")
            # Final fallback - set safe default values
            self.show_placeholder_data()
            
    def show_sample_data(self):
        """Show sample data when no real data is available"""
        sample_labels = ["Candidate A", "Candidate B", "Candidate C"]
        sample_x_values = [25, 40, 15]
        sample_y_values = [1, 2, 3]
        self.makeBarChart(sample_labels, sample_x_values, sample_y_values)
        
    def show_placeholder_data(self):
        """Show placeholder data to prevent chart errors"""
        try:
            bar_chart = self.ids.barchart
            # Use distinct values to prevent division by zero
            bar_chart.x_values = [1, 2]
            bar_chart.y_values = [1, 2]
            bar_chart.x_labels = ["No Data", "Available"]
            print("Placeholder data set successfully")
        except Exception as e:
            print(f"Error setting placeholder data: {e}")
        
    def debug_database_connection(self):
        """Debug method to test database connection and data"""
        print("=== DATABASE DEBUG INFO ===")
        print(f"Database initialized: {self.db_initialized}")
        print(f"VotingDB object: {self.votingDB}")
        print(f"Categories: {self.categories}")
        
        if self.votingDB and hasattr(self.votingDB, 'return_categories'):
            try:
                categories = self.votingDB.return_categories()
                print(f"Categories from DB: {categories}")
                
                if categories and len(categories) > 0:
                    first_cat = categories[0]
                    if hasattr(self.votingDB, 'get_label_and_value_in_cat'):
                        data = self.votingDB.get_label_and_value_in_cat(first_cat)
                        print(f"Sample data for '{first_cat}': {data}")
                        
            except Exception as e:
                print(f"Error during database debug: {e}")
        print("=== END DEBUG INFO ===")
        
    def test_with_sample_data(self):
        """Test the chart with known working data"""
        print("Testing with sample data...")
        test_labels = ["Candidate A", "Candidate B", "Candidate C"]
        test_x_values = [25, 40, 15]  # Vote counts - different values
        test_y_values = [1, 2, 3]     # Y positions - different values
        self.makeBarChart(test_labels, test_x_values, test_y_values)