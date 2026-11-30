"""
Printer Queu Builder

"""

import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
import pathlib
import re
import csv

	

class PrinterQueuBuilderGUI:
	def __init__(self, root):
		self.root = root
				
		
		
		self.rvws_data = {}
		self.backend_data = {}
		self.merged_data = {}
		self.filtered_data = []
		self.blacklist = ["91782P01"]
		self.default_timeframe = "01 years"
		self.sorting_column = "Quantity"
		self.sorting_asc = False
		self.advance_options = False
		self.weighted_sales_keywords = {
			"01 months":"sales_01months_weighted",
			"03 months":"sales_03months_weighted",
			"06 months":"sales_06months_weighted",
			"01 years":"sales_01years_weighted",
			"02 years":"sales_02years_weighted",
			"03 years":"sales_03years_weighted",
			"04 years":"sales_04years_weighted",
			"05 years":"sales_05years_weighted",
			"06 years":"sales_06years_weighted"
			}
		self.projection_keywords = {
			"01 months":"projection_01months",
			"03 months":"projection_03months",
			"06 months":"projection_06months",
			"01 years":"projection_01years",
			"02 years":"projection_02years",
			"03 years":"projection_03years",
			"04 years":"projection_04years",
			"05 years":"projection_05years",
			"06 years":"projection_06years"
			}
		self.sale_keywords = {
			"01 months":"sales_01months",
			"03 months":"sales_03months",
			"06 months":"sales_06months",
			"01 years":"sales_12months",
			"02 years":"sales_24months",
			"18 months":"sales_18months"
			}
		self.total_needed = {
			"01 years":0,
			"02 years":0,
			"03 years":0,
			"04 years":0,
			"05 years":0,
			"06 years":0
			}
		
		self.table_columns = {
			"Code":"reference",
			"Name":"name",
			"Priority":"priority",
			"Quantity":"quantity",
			"Sales":"sales",
			"Projection":"projection",
			"Proj. 6 Years":"projection_06years",
			"Tdrive Stock":"stock_folder",
			"Backend Stock":"stock_backend",
			"CMYK":"cmyk",
			"White":"white",
			"Frost":"frost",
			"Gloss":"gloss"
			#active, id_product, id_category_default, id_product_attribute
			}
		self.build_gui()	

		
	def build_gui(self):
		
		self.root.title("Printer Queu Builder")
	   
		self.styles = ttk.Style()
		self.styles.configure("Button_green.TButton", background="green")
		self.styles.configure("Button_red.TButton", background="red")
		 
		notebook = ttk.Notebook(self.root)
		notebook.pack(fill='both', expand=True, padx=10, pady=10)
		
		
		search_tab = ttk.Frame(notebook)
		blacklist_tab = ttk.Frame(notebook)
		search_tab.columnconfigure(2, weight=1)
		search_tab.rowconfigure(8, weight=1)
		
		notebook.add(search_tab, text=" File Search ")
		notebook.add(blacklist_tab, text=" Blacklist Manager ")
		
		self.blacklist_widget = tk.Text(blacklist_tab, width=20, height=20, wrap="none")
		self.blacklist_widget.grid(row=1, column=1)
		
		self.rvw_directory = ttk.Button(search_tab, text = "RVW Directory", command= self.get_rvws)
		self.rvw_directory.grid(row=2, column=1, padx=2, pady=(4,4), sticky=tk.NW)
		
		self.inventory_file = ttk.Button(search_tab, text = "Invetory File", command= self.get_csv)
		self.inventory_file.grid(row=2, column=2, padx=2, pady=(4,4), sticky=tk.NW)
		
		self.total_prints_needed_frame = tk.LabelFrame(search_tab, text= "Net projections: "+ self.default_timeframe)
		self.total_prints_needed_frame.grid(row=2, column=4, padx=1, pady=1, sticky=tk.W)
		self.total_prints_needed_widget=tk.Label(self.total_prints_needed_frame, text="0")
		self.total_prints_needed_widget.grid(row=1, column=1)
		
		
		# Search text filter
		self.search_widget = tk.Entry(search_tab)
		self.search_widget.grid(row=5, column=1, padx=4, pady=4, sticky="ew", columnspan = 3)
		self.search_widget.bind("<Return>", self.automatic_search)
		
		self.search_button = ttk.Button(search_tab, text = "Search", command= self.do_search)
		self.search_button.grid(row=6, column=1, padx=4, pady=4, sticky=tk.W)
		
		#########################
		##### ADVANCE OPTIONS #####
		#########################
		
		# Upper Frame
		self.upper_options_frame = tk.Frame(search_tab)
		#self.upper_options_frame.grid(row=2, column=3, padx=2, pady=(4,4), columnspan = 5, sticky=tk.W)
		
		self.toggle_btn = tk.Button(search_tab, text="...",bd=0, command= self.toggle_advance_options)
		self.toggle_btn.grid(row=2, column=5, sticky="ne")
		
		# RVW availability
		rvw_status_options = tk.LabelFrame(self.upper_options_frame, text= "RVW File status")
		rvw_status_options.grid(row=1, column=3, padx=1, pady=1, sticky=tk.E, rowspan = 4)
		self.rvw_filter = tk.IntVar(rvw_status_options, value=-1)
		tk.Radiobutton(rvw_status_options, text="NA", variable=self.rvw_filter, value=-1).grid(row=1, column=0, sticky=tk.W)
		tk.Radiobutton(rvw_status_options, text="Show Available", variable=self.rvw_filter, value=1).grid(row=2, column=0, sticky=tk.W)
		tk.Radiobutton(rvw_status_options, text="Show Unavailable", variable=self.rvw_filter, value=0).grid(row=3, column=0, sticky=tk.W)
		
		# Backend availability
		backend_status_options = tk.LabelFrame(self.upper_options_frame, text= "Backend status")
		backend_status_options.grid(row=1, column=4, padx=1, pady=1, sticky=tk.E, rowspan = 4)
		self.backend_filter = tk.IntVar(backend_status_options, value=-1)
		tk.Radiobutton(backend_status_options, text="NA", variable=self.backend_filter, value=-1).grid(row=1, column=0, sticky=tk.W)
		tk.Radiobutton(backend_status_options, text="Show Available", variable=self.backend_filter, value=1).grid(row=2, column=0, sticky=tk.W)
		tk.Radiobutton(backend_status_options, text="Show Unavailable", variable=self.backend_filter, value=0).grid(row=3, column=0, sticky=tk.W)
		
		
		
		# Miscellanous options
		misc_options_frame = tk.LabelFrame(self.upper_options_frame, text= "Misc")
		misc_options_frame.grid(row=1, column=5, padx=1, pady=1, rowspan = 4, sticky=tk.E)
		self.delete_blacklist_variable = tk.BooleanVar(value = True)
		delete_blacklist_q = tk.Checkbutton(misc_options_frame, variable = self.delete_blacklist_variable, text="Delete blacklisted codes")
		delete_blacklist_q.grid(row=0, column=0, padx=1, pady=1,sticky=tk.W)
		ignore_nofiles_q = tk.Checkbutton(misc_options_frame, text="placeholder")
		ignore_nofiles_q.grid(row=1, column=0, padx=1, pady=1,sticky=tk.W)
		self.normalize_quantities_variable = tk.BooleanVar(value = True)
		normalize_quantities_widget = tk.Checkbutton(misc_options_frame, variable = self.normalize_quantities_variable, text="Normalize quantities")
		normalize_quantities_widget.grid(row=2, column=0, padx=1, pady=1,sticky=tk.W)
		
		##### LOWER OPTIONS #####
		
		self.lower_options_frame = tk.Frame(search_tab)
		self.lower_options_frame.grid(row=4, column=4, columnspan=2, rowspan = 4, sticky=tk.W)
		
		# Sales timeframe options
		sales_selection_frame = tk.LabelFrame(self.lower_options_frame, text= "Sales/Project timeframe")
		sales_selection_frame.grid(row=1, column=1, padx=1, pady=1, rowspan = 2)
		self.sales_selection_widget = ttk.Combobox(sales_selection_frame, values=list(self.weighted_sales_keywords.keys()) , state="readonly"  )
		self.sales_selection_widget.set(self.default_timeframe)
		self.sales_selection_widget.grid(row=1, column=1, padx=1, pady=1)
		
		# Backend stock filter
		backend_stock_frame = tk.LabelFrame(self.lower_options_frame, text= "Backend stock")
		backend_stock_frame.grid(row=3, column=1, padx=1, pady=1, rowspan = 2)
		self.backend_stock_widget = ttk.Combobox(backend_stock_frame,values=[""], state="readonly")
		self.backend_stock_widget.grid(row=1, column=1, padx=1, pady=1)
		
		
		# RVW stock filter
		#tfolder_stock_frame = tk.LabelFrame(self.lower_options_frame, text= "Tdrive stock")
		#tfolder_stock_frame.grid(row=3, column=1, padx=1, pady=1, rowspan = 2)
		#self.tfolder_stock_widget = ttk.Combobox(tfolder_stock_frame,values=[""], state="readonly" )
		#self.tfolder_stock_widget.grid(row=1, column=1, padx=1, pady=1)
	   
		# White Filter
		white_options = tk.LabelFrame(self.lower_options_frame, text= "White layer")
		white_options.grid(row=1, column=2, padx=1, pady=1, rowspan = 4, sticky=tk.E)
		self.white_filter = tk.IntVar(white_options, value=-1)
		tk.Radiobutton(white_options, text="NA", variable=self.white_filter, value=-1).grid(row=1, column=0, sticky=tk.W)
		tk.Radiobutton(white_options, text="Yes", variable=self.white_filter, value=1).grid(row=2, column=0, sticky=tk.W)
		tk.Radiobutton(white_options, text="No", variable=self.white_filter, value=0).grid(row=3, column=0, sticky=tk.W)
		
		#Frost filter
		frost_options = tk.LabelFrame(self.lower_options_frame, text= "Frost layer")
		frost_options.grid(row=1, column=3, padx=1, pady=1, rowspan = 4, sticky=tk.E)
		self.frost_filter = tk.IntVar(frost_options, value=-1)
		tk.Radiobutton(frost_options, text="NA", variable=self.frost_filter, value=-1).grid(row=1, column=0, sticky=tk.W)
		tk.Radiobutton(frost_options, text="Yes",variable=self.frost_filter, value=1).grid(row=2, column=0, sticky=tk.W)
		tk.Radiobutton(frost_options, text="No", variable=self.frost_filter, value=0).grid(row=3, column=0, sticky=tk.W)
		
		# CMYK filter
		cmyk_options = tk.LabelFrame(self.lower_options_frame, text= "CMYK layer")
		cmyk_options.grid(row=1, column=4, padx=1, pady=1, rowspan = 4, sticky=tk.E)
		self.cmyk_filter = tk.IntVar(cmyk_options, value=-1)
		tk.Radiobutton(cmyk_options, text="NA", variable=self.cmyk_filter, value=-1).grid(row=1, column=0, sticky=tk.W)
		tk.Radiobutton(cmyk_options, text="Yes", variable=self.cmyk_filter, value=1).grid(row=2, column=0, sticky=tk.W)
		tk.Radiobutton(cmyk_options, text="No", variable=self.cmyk_filter, value=0).grid(row=3, column=0, sticky=tk.W)
		
		# gloss filter
		gloss_options = tk.LabelFrame(self.lower_options_frame, text= "Gloss layer")
		gloss_options.grid(row=1, column=5, padx=1, pady=1, rowspan = 4, sticky=tk.E)
		self.gloss_filter = tk.IntVar(cmyk_options, value=-1)
		tk.Radiobutton(gloss_options, text="NA", variable=self.gloss_filter, value=-1).grid(row=1, column=0, sticky=tk.W)
		tk.Radiobutton(gloss_options, text="Yes", variable=self.gloss_filter, value=1).grid(row=2, column=0, sticky=tk.W)
		tk.Radiobutton(gloss_options, text="No", variable=self.gloss_filter, value=0).grid(row=3, column=0, sticky=tk.W)
		
		
	   
	    
		
		# Tree View / search results
		self.search_result_widget = ttk.Treeview(search_tab, columns=tuple(self.table_columns.keys()), show="headings")
		self.search_result_widget.grid(row=8, column=1,  padx=1, pady=5, columnspan = 5, sticky="ns")
		self.search_result_widget.bind("<Control-c>", self.copy_selection)
		
		for col in self.table_columns:
			self.search_result_widget.heading(column=col, text=col, command=lambda c=col: self.header_click(c))
			self.search_result_widget.column(col, width=120, anchor="center")
		#self.search_result_widget.insert(self.search_result_widget, 1, ("mytext","mytext2","mytext3") )
		
	def dummy_function(self):
		return
		
	def get_rvws(self):
		folder_path = tk.filedialog.askdirectory(title="RVWs master folder")
		print(folder_path)
		pattern = r"([A-Z0-9]{8}) ?V?_?([CX][GX][FX][WX])\w*\.rvw"
		self.rvws_data = {}
		rvws_stocks = {}
		
		if folder_path == ():
			self.rvw_directory.configure(style = "Button_red.TButton")
			return
		try:
			formated_folder_path = pathlib.Path(folder_path)
			files = [(str(myfile.name), str(myfile.parent.name)) for myfile in formated_folder_path.rglob("??????*.rvw") if myfile.is_file()]	
			
			for myfile in files:
				reference = myfile[0][:8]
				if reference in list(self.rvws_data.keys()):
					self.rvws_data[reference]["duplicate"]= True
					print("duplicated!")
				else:
					match = re.search(pattern, myfile[0], re.IGNORECASE)
					if match:
						cmyk  = match.group(2)[0] == 'C'
						gloss = match.group(2)[1] == 'G'
						frost = match.group(2)[2] == 'F'
						white = match.group(2)[3] == 'W'
						self.rvws_data[reference] = {"reference":reference,"stock_folder":myfile[1], "duplicate":False, "cmyk":cmyk, "gloss":gloss,"frost":frost,"white":white}
						rvws_stocks[myfile[1]] = True
					
		except ArithmeticError:
			print("exception!")
		if self.rvws_data: 
			print(next(iter(self.rvws_data.values())))
			self.rvw_directory.configure(style = "Button_green.TButton")
		else:
			self.rvw_directory.configure(style = "Button_red.TButton")
		
		#self.tfolder_stock_widget["values"] = [""] + sorted(list(rvws_stocks.keys()))
		self.merge_dictionaries()
	
	def get_csv(self):
		folder_path = tk.filedialog.askopenfilename(title="cvs file", filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
		print(folder_path)
		self.backend_data = {}
		backend_stock = {}
		self.total_needed = {
			"01 months":0,
			"03 months":0,
			"06 months":0,
			"01 years":0,
			"02 years":0,
			"03 years":0,
			"04 years":0,
			"05 years":0,
			"06 years":0
			}
		if not folder_path:
			self.inventory_file.configure(style = "Button_red.TButton")
			return

		with open(folder_path, mode='r', newline='',encoding='utf-8') as file:
				predata = csv.DictReader(file, delimiter=';')
				for myentry in predata:
					reference = myentry["reference"]
					self.backend_data[reference] = myentry
					backend_stock[myentry["stock_backend"]] = True
					
					try:
						normalized_q = int(self.backend_data[reference]["normalized_quantity"])
					except:
						normalized_q = 0

					# Loop for using CSV data to fill the projections for each timeframe (based on weighted sales); Also add up "total needed"
					for timeframe in self.total_needed:
						try:   
							weighted_sales = int(self.backend_data[reference][self.weighted_sales_keywords.get(timeframe)])
							self.backend_data[reference][self.projection_keywords.get(timeframe)]= normalized_q-weighted_sales

						except:
							weighted_sales = 0
							self.backend_data[reference][self.projection_keywords.get(timeframe)]= None
						
						if weighted_sales > normalized_q:
							self.total_needed[timeframe] -= weighted_sales - normalized_q

		
		self.total_prints_needed_widget.configure(text=self.total_needed[self.default_timeframe])
		self.backend_stock_widget["values"] = [""] + sorted(list(backend_stock.keys()))
		if self.backend_data: 
			self.inventory_file.configure(style = "Button_green.TButton")
		else:
			self.inventory_file.configure(style = "Button_red.TButton")
		self.merge_dictionaries()
			
	def merge_dictionaries(self):
		n=0
		m=0
		
		if self.rvws_data or self.inventory_file:
			print("value accepted")
			
			self.merged_data = self.rvws_data.copy()
			for key in self.backend_data:
				
				if key in self.merged_data:
					self.merged_data[key] = self.merged_data[key]|self.backend_data[key]
					n+=1
				else:
					self.merged_data[key] = self.backend_data[key]
					m+=1
		else:
			print("no input")	
		if self.merged_data: print(list(self.merged_data.keys())[0],list(self.merged_data.values())[0],)
		print("n= ",n,"  m= ",m)
		print("rvw= ",len(self.rvws_data),"  inventory_file= ",len(self.backend_data), "  merged= ",len(self.merged_data))
	
	def do_search(self):
		self.filter_data()
		self.update_table()
	
	def automatic_search(self, event):
		self.filter_data()
		self.update_table()
	
	def header_click(self, column_name):
		if column_name in self.table_columns.keys():
			
			if self.sorting_column == column_name:
				self.sorting_asc = not self.sorting_asc
			else:
				self.sorting_asc = False
			
			self.sorting_column = column_name
			
			self.filtered_data.sort(key=lambda x: self.sorting_function(x,self.table_columns[column_name]),reverse=self.sorting_asc  )
			self.update_table()
			print("header clicked! ", column_name," | ",self.table_columns[column_name] )
		
	
	def toggle_advance_options(self):
		if self.advance_options:
			self.upper_options_frame.grid_remove()
			self.advance_options = False
		else:
			self.upper_options_frame.grid(row=2, column=4, padx=2, pady=(4,4), sticky=tk.W)
			self.advance_options = True
		
	def filter_data(self):
		white_filter = self.white_filter.get()
		cmyk_filter = self.cmyk_filter.get()
		frost_filter = self.frost_filter.get()
		gloss_filter = self.gloss_filter.get()
		
		backend_stock = self.backend_stock_widget.get()
		#tfolder_stock = self.tfolder_stock_widget.get()
		
		search_string = self.search_widget.get()
		
		blacklist_filter = self.delete_blacklist_variable.get()
		self.blacklist = [str(line[:8]).lower() for line in self.blacklist_widget.get("1.0","end-1c").splitlines() if len(line) >= 8]
		
		rvw_filter = self.rvw_filter.get()
		backend_filter = self.backend_filter.get()
		
		sales_timeframe = self.sales_selection_widget.get()
		
		
		if self.normalize_quantities_variable.get():
			self.table_columns["Quantity"] = "normalized_quantity"
		else:
			self.table_columns["Quantity"] =  "quantity"
		
		print(white_filter," | ",cmyk_filter," | ",frost_filter," | ",backend_stock," | ",search_string) ## tfolder_stock," | ",
		self.filtered_data = list(self.merged_data.values())
		
		if white_filter != -1:
			print("we entered white filter")
			self.filtered_data = [data_row for data_row in self.filtered_data if data_row.get("white") == white_filter]
		if cmyk_filter != -1:
			print("we entered cmyk filter")
			self.filtered_data = [data_row for data_row in self.filtered_data if data_row.get("cmyk") == cmyk_filter]
		if frost_filter != -1:
			print("we entered frost filter")
			self.filtered_data = [data_row for data_row in self.filtered_data if data_row.get("frost") == frost_filter]
		if gloss_filter != -1:
			print("we entered gloss filter")
			self.filtered_data = [data_row for data_row in self.filtered_data if data_row.get("gloss") == gloss_filter]
		if rvw_filter != -1:
			print("we entered rvw availability filter")
			self.filtered_data = [data_row for data_row in self.filtered_data if (data_row.get("stock_folder")!=None) == rvw_filter]
		if backend_filter != -1:
			print("we entered backend availability filter")
			self.filtered_data = [data_row for data_row in self.filtered_data if (data_row.get("stock_backend")!=None) == backend_filter]
		if backend_stock != "":
			print("we entered backend filter")
			self.filtered_data = [data_row for data_row in self.filtered_data if data_row.get("stock_backend") == backend_stock]
		#if tfolder_stock != "":
		#	print("we entered tdrive filter")
		#	self.filtered_data = [data_row for data_row in self.filtered_data if data_row.get("stock_folder") == tfolder_stock]
		if search_string != "":
			print("we search pattern filter")
			self.filtered_data = [data_row for data_row in self.filtered_data if search_string.lower() in data_row.get("reference").lower() ]
		if blacklist_filter:
			print("we entered blacklist filter")
			self.filtered_data = [data_row for data_row in self.filtered_data if data_row.get("reference").lower() not in self.blacklist ]
		
		#for row_dic in self.filtered_data:
			#try:
			#	row_sales = int(row_dic[sales_timeframe])
			#	row_sales = int(row_dic[sales_timeframe])
			#	quantity = int(row_dic[self.table_columns["Quantity"]])
			#	normalized_quantity = int(row_dic["normalized_quantity"])
			#	
			#	row_dic["sales"]=row_sales				
			#	row_dic["projection"]= normalized_quantity-row_sales
			#	
			#except:
			#	row_dic["sales"] = "Na"
			#	row_dic["projection"] = None


		self.table_columns["Sales"]= self.sale_keywords.get(sales_timeframe)
		self.table_columns["Projection"]= self.projection_keywords.get(sales_timeframe)
		self.total_prints_needed_widget.configure(text= str(self.total_needed.get(sales_timeframe)))
		self.total_prints_needed_frame.configure(text="Net projections: "+ sales_timeframe)
		self.sorting_asc = False
		self.sorting_column = "Priority"
		self.filtered_data.sort(key=lambda x: self.sorting_function(x,self.table_columns["Projection"])  )
		self.filtered_data.sort(key=lambda x: self.sorting_function(x,self.table_columns["Priority"])  )
		
		return
		
				
	def update_table(self):
		self.search_result_widget.delete(*self.search_result_widget.get_children())	
		counter = 0 
		self.search_result_widget.tag_configure("normal_even", background="#F0F0F0")
		self.search_result_widget.tag_configure("normal_odd", background="#E0E0E0")
		self.search_result_widget.tag_configure("blacklisted", background="#777777")
		self.search_result_widget.tag_configure("duplicated", background="#FF7F7F")
		self.search_result_widget.tag_configure("priority1_even", background="#FFF4E5")
		self.search_result_widget.tag_configure("priority1_odd", background="#F7F2D4")
		self.search_result_widget.tag_configure("priority2_even", background="#FFF4E5")
		self.search_result_widget.tag_configure("priority2_odd", background="#FFEDD5")
		
		
		for data_row in self.filtered_data:
			code = data_row.get("reference")
			name = data_row.get("name")
			tdrive_stock = data_row.get("stock_folder")
			backend_stock= data_row.get("stock_backend")
			cmyk = data_row.get("cmyk")
			white = data_row.get("white")
			frost = data_row.get("frost")
			gloss = data_row.get("gloss")
			quantity = data_row.get(self.table_columns["Quantity"])
			sales = data_row.get(self.sale_keywords.get(self.sales_selection_widget.get()))
			projection = data_row.get(self.projection_keywords.get(self.sales_selection_widget.get()))
			projection6y = data_row.get("projection_06years")
			priority = data_row.get("priority")

			
			if code.lower() in self.blacklist:
				mytag = "blacklisted"
				print("blacklisted tag found")
			elif data_row.get("duplicate"):
				print("duplicated tag found")
				mytag = "duplicated"
			elif counter % 2:
				if priority == "1":
					mytag = "priority1_even"
				elif priority == "2":
					mytag = "priority2_even"
				else:
					mytag = "normal_even"
			else:
				if priority == "1":
					mytag = "priority1_odd"
				elif priority == "2":
					mytag = "priority2_odd"
				else:
					mytag = "normal_odd"
			
			values_tuples = tuple(( "" if y is None else y) for y in  [code,name,priority,quantity,sales, projection,projection6y, tdrive_stock,backend_stock,cmyk,white,frost,gloss])
			self.search_result_widget.insert("", "end", values=values_tuples, tags=mytag)
			
			counter +=1
			if counter >= 99: break
		
		return
		
	def copy_selection(self, event):

		tree = self.search_result_widget
		
		selected_items = tree.selection()
		if not selected_items:
			return	
		codes = []
		for item in selected_items:
			values = tree.item(item, "values")
			if values:
				codes.append(str(values[0]))
		copy_text = "\n".join(codes)
		tree.clipboard_clear()
		tree.clipboard_append(copy_text)
		
	def sorting_function(self, mydic, keyword):
		row_value= mydic.get(keyword)
		try:
			numeric_value = int(row_value)
		except:
			numeric_value =	100000
		result = (
            (row_value is None),
            (numeric_value),
            (row_value)
        )
		return result		

	

def main():
	root = tk.Tk()
	app = PrinterQueuBuilderGUI(root)
	root.mainloop()


if __name__ == "__main__":
	main()
