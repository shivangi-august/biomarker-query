import streamlit as st
import pandas as pd
from db import connect_and_execute_clickhouse
import re
import json
import os
from datetime import datetime

def parse_query_conditions(query, bmid):
    """Extract filter conditions from a generated query"""
    conditions = {
        'name_include_pattern': '',
        'name_exclude_pattern': '',
        'unit_filter': [],
        'unit_include_pattern': '',
        'unit_exclude_pattern': '',
        'validate_numeric': False,
        'validate_not_empty': False,
        'validate_not_null': False,
        'use_range': False,
        'min_value': 0.1,
        'max_value': 50.0,
        'use_normalization': False,
        'normalization_rules': ''
    }

    # Extract name filters (both include and exclude)
    # Find all match(name, ...) patterns
    include_match = re.search(r"(?<!NOT )match\(name, '([^']+)'\)", query)
    if include_match:
        conditions['name_include_pattern'] = include_match.group(1)

    exclude_match = re.search(r"NOT match\(name, '([^']+)'\)", query)
    if exclude_match:
        conditions['name_exclude_pattern'] = exclude_match.group(1)

    # Extract unit filter (exact match)
    if "unit IN (" in query:
        match = re.search(r"unit IN \(([^)]+)\)", query)
        if match:
            units_str = match.group(1)
            conditions['unit_filter'] = [u.strip().strip("'") for u in units_str.split(',')]

    # Extract unit patterns (both include and exclude)
    unit_include_match = re.search(r"(?<!NOT )match\(unit, '([^']+)'\)", query)
    if unit_include_match:
        conditions['unit_include_pattern'] = unit_include_match.group(1)

    unit_exclude_match = re.search(r"NOT match\(unit, '([^']+)'\)", query)
    if unit_exclude_match:
        conditions['unit_exclude_pattern'] = unit_exclude_match.group(1)

    # Extract value validations
    conditions['validate_numeric'] = "value REGEXP" in query
    conditions['validate_not_empty'] = "value <> ''" in query
    conditions['validate_not_null'] = "value IS NOT NULL" in query

    # Extract value range
    if "BETWEEN" in query:
        match = re.search(r"BETWEEN ([\d.]+) AND ([\d.]+)", query)
        if match:
            conditions['use_range'] = True
            conditions['min_value'] = float(match.group(1))
            conditions['max_value'] = float(match.group(2))

    # Extract normalization
    if "CASE" in query and "ELSE CAST" in query:
        conditions['use_normalization'] = True
        # Extract WHEN-THEN rules
        matches = re.findall(r"(WHEN [^E]+ THEN [^\n]+)", query)
        if matches:
            conditions['normalization_rules'] = '\n'.join([m.strip() for m in matches])

    return conditions

st.set_page_config(page_title="Biomarker Query", layout="wide")

st.title("Biomarker Query")
st.markdown("Build and validate SQL queries for biomarker filtering")

# Sidebar: Biomarker Selection
st.sidebar.header("1️⃣ Select Biomarker")

# Get all unique BMIDs from database
if 'bmid_list' not in st.session_state:
    bmid_query = "SELECT DISTINCT bmid FROM extracted_biomarkers ORDER BY bmid ASC"
    result = connect_and_execute_clickhouse(bmid_query)
    if result:
        st.session_state['bmid_list'] = [row[0] for row in result]
    else:
        st.session_state['bmid_list'] = ["hemoglobin", "creatinine", "alt"]

bmid = st.sidebar.selectbox("Select BMID", options=[""] + st.session_state['bmid_list'], help="Choose a biomarker ID")

if bmid:
    st.header(f"Building query for: **{bmid.upper()}**")
    
    # Load existing query if available
    if 'loaded_bmid' not in st.session_state or st.session_state['loaded_bmid'] != bmid:
        st.session_state['loaded_bmid'] = bmid
        
        # Clear old data from previous BMID
        keys_to_clear = ['names_df', 'all_names_df', 'units_df', 'all_units_df', 'preview_df',
                        'name_include_pattern', 'name_exclude_pattern',
                        'last_name_include_pattern', 'last_name_exclude_pattern',
                        'unit_include_pattern', 'unit_exclude_pattern', 'unit_filter', 'unit_multiselect',
                        'last_unit_include_pattern', 'last_unit_exclude_pattern', 'last_unit_filter']
        for key in keys_to_clear:
            if key in st.session_state:
                del st.session_state[key]
        
        definitions_file = "query_definitions.py"
        if os.path.exists(definitions_file):
            try:
                import importlib.util
                spec = importlib.util.spec_from_file_location("query_definitions", definitions_file)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                definitions = module.query_definitions
                if bmid in definitions:
                    st.session_state['generated_query'] = definitions[bmid]['query']
                    # Parse and load conditions
                    conditions = parse_query_conditions(definitions[bmid]['query'], bmid)
                    st.session_state.update(conditions)
                    # Auto-load names_df
                    name_query = f"""
                    SELECT name, COUNT(*) as count
                    FROM extracted_biomarkers
                    WHERE bmid = '{bmid}'
                    GROUP BY name
                    ORDER BY count DESC
                    """
                    result = connect_and_execute_clickhouse(name_query)
                    if result:
                        df_names = pd.DataFrame(result, columns=['name', 'count'])
                        st.session_state['names_df'] = df_names
                        st.session_state['all_names_df'] = df_names.copy()  # Keep a copy of all names
                    # Auto-load units_df too
                    unit_query = f"""
                    SELECT unit,
                           COUNT(*) as count,
                           min(CAST(value AS FLOAT)) as min_value,
                           max(CAST(value AS FLOAT)) as max_value,
                           median(CAST(value AS FLOAT)) as median_value
                    FROM extracted_biomarkers
                    WHERE bmid = '{bmid}' AND value REGEXP '^[0-9]+\\.?[0-9]*$'
                    GROUP BY unit
                    ORDER BY count DESC
                    """
                    result = connect_and_execute_clickhouse(unit_query)
                    if result:
                        df_units = pd.DataFrame(result, columns=['unit', 'count', 'min', 'max', 'median'])
                        st.session_state['units_df'] = df_units
                        st.session_state['all_units_df'] = df_units.copy()  # Keep a copy of all units
                    st.info(f"✅ Loaded existing query for {bmid}")
            except:
                pass
    
    # Step 1: Explore raw data
    st.subheader("📊 Step 1: Explore Raw Data")
    
    with st.expander("🔍 View Sample Records", expanded=False):
        preview_query = f"""
        SELECT name, unit, value, COUNT(*) as count
        FROM extracted_biomarkers
        WHERE bmid = '{bmid}'
        GROUP BY name, unit, value
        ORDER BY count DESC
        LIMIT 100
        """
        
        if st.button("Load Sample Data"):
            with st.spinner("Loading..."):
                result = connect_and_execute_clickhouse(preview_query)
                if result:
                    df_preview = pd.DataFrame(result, columns=['name', 'unit', 'value', 'count'])
                    st.dataframe(df_preview, use_container_width=True)
                    st.session_state['preview_df'] = df_preview
    
    # Step 2: Name Filtering
    st.subheader("📝 Step 2: Filter by Name")

    col1, col2 = st.columns([1, 1])

    with col2:
        st.markdown("**Build name filter:**")

        name_include_pattern = st.text_area(
            "Include pattern (MATCH regex):",
            height=100,
            help="Regex pattern for names to INCLUDE.\nExample: (?i)hba1c|Hemoglobin|Glycated",
            key="name_include_pattern"
        )

        name_exclude_pattern = st.text_area(
            "Exclude pattern (NOT MATCH regex):",
            height=100,
            help="Regex pattern for names to EXCLUDE.\nExample: (?i)ratio|index|calculated",
            key="name_exclude_pattern"
        )

        # Preview matched names (accepted)
        if st.button("Preview Name Filter") and ('all_names_df' in st.session_state or 'names_df' in st.session_state):
            df_to_filter = st.session_state.get('all_names_df', st.session_state.get('names_df'))
            matched = df_to_filter.copy()

            # Apply include filter
            if name_include_pattern:
                try:
                    matched = matched[
                        matched['name'].str.contains(
                            name_include_pattern,
                            case=False,
                            na=False,
                            regex=True
                        )
                    ]
                except Exception as e:
                    st.error(f"Invalid include regex: {e}")

            # Apply exclude filter
            if name_exclude_pattern:
                try:
                    matched = matched[
                        ~matched['name'].str.contains(
                            name_exclude_pattern,
                            case=False,
                            na=False,
                            regex=True
                        )
                    ]
                except Exception as e:
                    st.error(f"Invalid exclude regex: {e}")

            st.write(f"**Matched {len(matched)} names (after include + exclude):**")
            st.dataframe(matched, height=200)

    with col1:
        st.markdown("**Get all unique names:**")
        # Retrieve filter values from session_state after widgets are rendered
        name_include_pattern = st.session_state.get('name_include_pattern', "")
        name_exclude_pattern = st.session_state.get('name_exclude_pattern', "")
        show_unaccepted = bool(name_include_pattern or name_exclude_pattern)

        # Auto-reload if filter changed
        filter_changed = (st.session_state.get('last_name_include_pattern', None) != name_include_pattern or
                         st.session_state.get('last_name_exclude_pattern', None) != name_exclude_pattern)

        if st.button("Load Unique Names") or 'names_df' not in st.session_state or filter_changed:
            if show_unaccepted:
                # Build inverse SQL condition for unaccepted names
                # Unaccepted = NOT (include_match) OR exclude_match
                conditions = []
                if name_include_pattern:
                    conditions.append(f"NOT match(name, '{name_include_pattern}')")
                if name_exclude_pattern:
                    conditions.append(f"match(name, '{name_exclude_pattern}')")

                if conditions:
                    inverse_condition = " OR ".join(conditions)
                    name_query = f"""
                    SELECT name, COUNT(*) as count
                    FROM extracted_biomarkers
                    WHERE bmid = '{bmid}' AND ({inverse_condition})
                    GROUP BY name
                    ORDER BY count DESC
                    """
                else:
                    name_query = f"""
                    SELECT name, COUNT(*) as count
                    FROM extracted_biomarkers
                    WHERE bmid = '{bmid}'
                    GROUP BY name
                    ORDER BY count DESC
                    """
            else:
                # No filter, show all unique names
                name_query = f"""
                SELECT name, COUNT(*) as count
                FROM extracted_biomarkers
                WHERE bmid = '{bmid}'
                GROUP BY name
                ORDER BY count DESC
                """
            result = connect_and_execute_clickhouse(name_query)
            if result:
                df_names = pd.DataFrame(result, columns=['name', 'count'])
                st.session_state['names_df'] = df_names
                # Always keep a copy of all names
                if not show_unaccepted:
                    st.session_state['all_names_df'] = df_names.copy()
            # Save last filter state AFTER loading
            st.session_state['last_name_include_pattern'] = name_include_pattern
            st.session_state['last_name_exclude_pattern'] = name_exclude_pattern

        names_df = st.session_state.get('names_df')
        if names_df is not None:
            if show_unaccepted:
                st.markdown("**Unaccepted names (not matching filter):**")
                st.dataframe(names_df, height=200)
            else:
                st.dataframe(names_df, height=300)
    
    # Step 3: Unit Filtering
    st.subheader("📏 Step 3: Filter by Unit")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("**Get all unique units:**")
        # Retrieve filter values from session_state after widgets are rendered
        unit_filter = st.session_state.get('unit_filter', [])
        unit_include_pattern = st.session_state.get('unit_include_pattern', "")
        unit_exclude_pattern = st.session_state.get('unit_exclude_pattern', "")
        show_unaccepted = bool(unit_filter or unit_include_pattern or unit_exclude_pattern)

        # Auto-reload if filter changed
        filter_changed = (st.session_state.get('last_unit_include_pattern', None) != unit_include_pattern or
                         st.session_state.get('last_unit_exclude_pattern', None) != unit_exclude_pattern or
                         st.session_state.get('last_unit_filter', None) != unit_filter)

        if st.button("Load Unique Units") or 'units_df' not in st.session_state or filter_changed:
            if show_unaccepted:
                # Build inverse SQL condition for unaccepted units
                # Unaccepted = NOT in selected OR NOT include_match OR exclude_match
                conditions = []
                if unit_filter:
                    units_str = "','".join(unit_filter)
                    conditions.append(f"unit NOT IN ('{units_str}')")
                if unit_include_pattern:
                    conditions.append(f"NOT match(unit, '{unit_include_pattern}')")
                if unit_exclude_pattern:
                    conditions.append(f"match(unit, '{unit_exclude_pattern}')")

                if conditions:
                    inverse_condition = " OR ".join(conditions)
                    unit_query = f"""
                    SELECT unit,
                           COUNT(*) as count,
                           min(CAST(value AS FLOAT)) as min_value,
                           max(CAST(value AS FLOAT)) as max_value,
                           median(CAST(value AS FLOAT)) as median_value
                    FROM extracted_biomarkers
                    WHERE bmid = '{bmid}' AND value REGEXP '^[0-9]+\\.?[0-9]*$' AND ({inverse_condition})
                    GROUP BY unit
                    ORDER BY count DESC
                    """
                else:
                    unit_query = f"""
                    SELECT unit,
                           COUNT(*) as count,
                           min(CAST(value AS FLOAT)) as min_value,
                           max(CAST(value AS FLOAT)) as max_value,
                           median(CAST(value AS FLOAT)) as median_value
                    FROM extracted_biomarkers
                    WHERE bmid = '{bmid}' AND value REGEXP '^[0-9]+\\.?[0-9]*$'
                    GROUP BY unit
                    ORDER BY count DESC
                    """
            else:
                # No filter, show all unique units
                unit_query = f"""
                SELECT unit,
                       COUNT(*) as count,
                       min(CAST(value AS FLOAT)) as min_value,
                       max(CAST(value AS FLOAT)) as max_value,
                       median(CAST(value AS FLOAT)) as median_value
                FROM extracted_biomarkers
                WHERE bmid = '{bmid}' AND value REGEXP '^[0-9]+\\.?[0-9]*$'
                GROUP BY unit
                ORDER BY count DESC
                """
            result = connect_and_execute_clickhouse(unit_query)
            if result:
                df_units = pd.DataFrame(result, columns=['unit', 'count', 'min', 'max', 'median'])
                st.session_state['units_df'] = df_units
                # Always keep a copy of all units
                if not show_unaccepted:
                    st.session_state['all_units_df'] = df_units.copy()
            # Save last filter state AFTER loading
            st.session_state['last_unit_include_pattern'] = unit_include_pattern
            st.session_state['last_unit_exclude_pattern'] = unit_exclude_pattern
            st.session_state['last_unit_filter'] = unit_filter

        units_df = st.session_state.get('units_df')
        if units_df is not None:
            if show_unaccepted:
                st.markdown("**Unaccepted units (not matching filter):**")
                st.dataframe(units_df, height=200)
            else:
                st.dataframe(units_df, height=300)

    with col2:
        st.markdown("**Build unit filter:**")

        # Multi-select for exact unit match
        if 'all_units_df' in st.session_state:
            available_units = st.session_state['all_units_df']['unit'].tolist()
        elif 'units_df' in st.session_state:
            available_units = st.session_state['units_df']['unit'].tolist()
        else:
            available_units = []

        if available_units:
            # Use a callback to handle state changes cleanly
            def on_unit_change():
                st.session_state['unit_filter'] = st.session_state['unit_multiselect']

            # Initialize if needed (for loading saved queries)
            if 'unit_multiselect' not in st.session_state and 'unit_filter' in st.session_state:
                # Filter to only valid units
                valid_units = [u for u in st.session_state['unit_filter'] if u in available_units]
                st.session_state['unit_multiselect'] = valid_units

            st.multiselect(
                "Select units to include (exact match):",
                options=available_units,
                key="unit_multiselect",
                on_change=on_unit_change,
                help="Select specific units to include"
            )
            # Keep unit_filter in sync
            st.session_state['unit_filter'] = st.session_state.get('unit_multiselect', [])

        st.markdown("**Or use regex patterns:**")

        unit_include_pattern = st.text_area(
            "Include pattern (MATCH regex):",
            height=80,
            help="Regex pattern for units to INCLUDE.\nExample: (?i)mg/dl|mg%",
            key="unit_include_pattern"
        )

        unit_exclude_pattern = st.text_area(
            "Exclude pattern (NOT MATCH regex):",
            height=80,
            help="Regex pattern for units to EXCLUDE.\nExample: (?i)ratio|%",
            key="unit_exclude_pattern"
        )

        # Preview unit filter
        if st.button("Preview Unit Filter"):
            df_to_filter = st.session_state.get('all_units_df', st.session_state.get('units_df'))
            if df_to_filter is None:
                st.warning("Please load units first")
            else:
                matched = df_to_filter.copy()

                # Apply exact match filter
                if st.session_state.get('unit_filter'):
                    matched = matched[matched['unit'].isin(st.session_state['unit_filter'])]

                # Apply include pattern
                if unit_include_pattern:
                    try:
                        matched = matched[
                            matched['unit'].str.contains(
                                unit_include_pattern,
                                case=False,
                                na=False,
                                regex=True
                            )
                        ]
                    except Exception as e:
                        st.error(f"Invalid include regex: {e}")

                # Apply exclude pattern
                if unit_exclude_pattern:
                    try:
                        matched = matched[
                            ~matched['unit'].str.contains(
                                unit_exclude_pattern,
                                case=False,
                                na=False,
                                regex=True
                            )
                        ]
                    except Exception as e:
                        st.error(f"Invalid exclude regex: {e}")

                st.write(f"**Matched {len(matched)} units (after all filters):**")
                st.dataframe(matched, height=200)
    
    # Step 4: Value Filtering
    st.subheader("🔢 Step 4: Filter by Value")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("**Value validation:**")
        
        validate_numeric = st.checkbox("Only numeric values", value=st.session_state.get('validate_numeric', True), key='validate_numeric_key')
        validate_not_empty = st.checkbox("Exclude empty values", value=st.session_state.get('validate_not_empty', True), key='validate_not_empty_key')
        validate_not_null = st.checkbox("Exclude NULL values", value=st.session_state.get('validate_not_null', True), key='validate_not_null_key')
        
        st.markdown("**Value range:**")
        use_range = st.checkbox("Apply value range filter", value=st.session_state.get('use_range', False), key='use_range_key')
        
        if use_range:
            col_min, col_max = st.columns(2)
            with col_min:
                min_value = st.number_input("Min value:", value=st.session_state.get('min_value', 0.1), step=0.1, key='min_value_key')
            with col_max:
                max_value = st.number_input("Max value:", value=st.session_state.get('max_value', 50.0), step=1.0, key='max_value_key')
    
    with col2:
        st.markdown("**Unit normalization (optional):**")
        
        use_normalization = st.checkbox("Normalize units", value=st.session_state.get('use_normalization', False), key='use_normalization_key')
        
        if use_normalization:
            st.markdown("**Add CASE statement for unit conversion:**")
            
            normalization_rules = st.text_area(
                "Enter normalization rules:",
                value=st.session_state.get('normalization_rules', """WHEN match(lower(unit),'(?i)ng/ml|pg/ml') THEN CAST(value AS FLOAT) * 100
WHEN match(lower(unit),'(?i)ug/ml') THEN CAST(value AS FLOAT) * 10
WHEN match(lower(unit),'(?i)ng/dl') THEN CAST(value AS FLOAT)"""),
                height=150,
                help="Format: WHEN condition THEN transformation",
                key='normalization_rules_key'
            )
    
    # Step 5: Generate Query
    st.subheader("🔨 Step 5: Generate Query")
    
    if st.button("🚀 Generate SQL Query", type="primary"):
        # Build the query
        query_parts = []
        
        # SELECT
        if use_normalization:
            query_parts.append("""SELECT 
  *,
  CASE """)
            query_parts.append(normalization_rules)
            query_parts.append("""
    ELSE CAST(value AS FLOAT)
  END AS normalized_value
FROM extracted_biomarkers AS eb""")
        else:
            query_parts.append("SELECT *\nFROM extracted_biomarkers AS eb")
        
        # WHERE
        where_clauses = [f"bmid = '{bmid}'"]
        
        # Name filters - include and exclude patterns
        name_include_pattern = st.session_state.get('name_include_pattern', "")
        name_exclude_pattern = st.session_state.get('name_exclude_pattern', "")
        if name_include_pattern:
            where_clauses.append(f"match(name, '{name_include_pattern}')")
        if name_exclude_pattern:
            where_clauses.append(f"NOT match(name, '{name_exclude_pattern}')")

        # Unit filters - exact match, include pattern, and exclude pattern
        unit_filter = st.session_state.get('unit_filter', [])
        unit_include_pattern = st.session_state.get('unit_include_pattern', "")
        unit_exclude_pattern = st.session_state.get('unit_exclude_pattern', "")

        if unit_filter:
            units_str = "','".join(unit_filter)
            where_clauses.append(f"unit IN ('{units_str}')")
        if unit_include_pattern:
            where_clauses.append(f"match(unit, '{unit_include_pattern}')")
        if unit_exclude_pattern:
            where_clauses.append(f"NOT match(unit, '{unit_exclude_pattern}')")
        
        # Value filters
        if validate_numeric:
            where_clauses.append("eb.value REGEXP '^[0-9]+\\\\.?[0-9]*$'")
        if validate_not_empty:
            where_clauses.append("eb.value <> ''")
        if validate_not_null:
            where_clauses.append("eb.value IS NOT NULL")
        if use_range:
            where_clauses.append(f"CAST(eb.value AS FLOAT) BETWEEN {min_value} AND {max_value}")
        
        # Combine
        query_parts.append("WHERE")
        query_parts.append("\n  AND ".join(where_clauses))
        
        final_query = "\n".join(query_parts)
        
        st.session_state['generated_query'] = final_query
    
    # Display generated query
    if 'generated_query' in st.session_state:
        st.markdown("### ✅ Generated Query:")
        st.code(st.session_state['generated_query'], language='sql')
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.download_button(
                label="📥 Download Query",
                data=st.session_state['generated_query'],
                file_name=f"{bmid}_query.sql",
                mime="text/plain"
            )
        
        with col2:
            if st.button("🧪 Test Query (Count)"):
                test_query = st.session_state['generated_query'].replace("SELECT *", "SELECT COUNT(*)")
                with st.spinner("Running test query..."):
                    result = connect_and_execute_clickhouse(test_query)
                    if result:
                        st.success(f"✅ Query returns **{result[0][0]:,}** records")
                    else:
                        st.error("❌ Query failed")
        
        with col3:
            if st.button("📊 Preview Results"):
                preview_query = st.session_state['generated_query'] + "\nLIMIT 100"
                with st.spinner("Loading preview..."):
                    result = connect_and_execute_clickhouse(preview_query)
                    if result:
                        st.dataframe(pd.DataFrame(result), use_container_width=True)
        
        # Save to definitions file
        st.markdown("### 💾 Save Query")
        query_name = st.text_input("Query name:", value=bmid)
        if st.button("Save to Definitions"):
            # Load existing definitions or create new
            definitions_file = "query_definitions.py"
            definitions = {}
            
            if os.path.exists(definitions_file):
                try:
                    import importlib.util
                    spec = importlib.util.spec_from_file_location("query_definitions", definitions_file)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    definitions = module.query_definitions
                except:
                    definitions = {}
            
            # Check if query already exists
            created_at = definitions.get(query_name, {}).get('created_at', datetime.now().isoformat())
            
            # Add or update query
            definitions[query_name] = {
                "query": st.session_state['generated_query'],
                "bmid": bmid,
                "created_at": created_at,
                "updated_at": datetime.now().isoformat()
            }
            
            # Save to file as Python dictionary
            with open(definitions_file, 'w') as f:
                f.write("query_definitions = {\n")
                for name, data in definitions.items():
                    f.write(f'    "{name}": {{\n')
                    f.write(f'        "query": """{data["query"]}\"\"\",\n')
                    f.write(f'        "bmid": "{data["bmid"]}",\n')
                    f.write(f'        "created_at": "{data["created_at"]}",\n')
                    f.write(f'        "updated_at": "{data.get("updated_at", data["created_at"])}"\n')
                    f.write("    },\n")
                f.write("}\n")
            
            st.success(f"✅ Saved query for {query_name}")