import streamlit as st
import pandas as pd
import model

def main():
    st.title("Course Scheduler with Gurobi")
    st.write("Welcome to the Course Scheduler application.")

    st.sidebar.header("Settings")
    st.sidebar.write("Simple MILP Model")
    st.sidebar.code("Max x + y + 2z\ns.t.\n  x + 2y + 3z <= 4\n  x + y >= 1\n  x,y,z binary")

    if st.button("Solve Optimization Problem"):
        with st.spinner("Solving..."):
            result = model.run_optimization()
        
        st.header("Results")
        st.subheader(f"Status: {result['status']}")
        
        if result['status'] == 'Optimal':
            st.metric("Objective Value", result['objective'])
            
            st.write("Variable Values:")
            st.json(result['variables'])
        else:
            st.error("Optimization failed to find an optimal solution.")

if __name__ == "__main__":
    main()
