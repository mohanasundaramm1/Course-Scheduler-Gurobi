import gurobipy as gp
from gurobipy import GRB
from sqlalchemy.orm import Session
from app.models import Student, Course, CourseOffering, StudentEnrollment
from app.schemas import OptimizationResult, ScheduleItem
from app.knowledge import PREREQUISITES, CORE_COURSES

class OptimizationEngine:
    def __init__(self, db: Session):
        self.db = db

    def optimize_schedule(self, student_id: str, target_term: str = "Spring2026", max_credits: int = None, include_summer: bool = True, mode: str = "standard") -> OptimizationResult:
        # 1. Fetch Student & Program Data
        student = self.db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise ValueError(f"Student {student_id} not found")
        
        program = student.program
        if not program:
            # Fallback if data issue
             max_credits_policy = 15
        else:
             max_credits_policy = 12 if program.level == "GR" else 15 # Conservative default

        # 2. Determine Max Credits (Policy Logic)
        if max_credits is None:
            max_credits = max_credits_policy

        # 3. Fetch History (Completed, Transferred)
        completed_enrollments = self.db.query(StudentEnrollment).filter(
            StudentEnrollment.student_id == student_id,
            StudentEnrollment.status == "completed"
        ).all()
        completed_course_ids = {e.course_id for e in completed_enrollments}
        
        # Add Transfers that Map to Internal Courses
        print(f"DEBUG: Student {student.id} has {len(student.transfers)} transfers.")
        for transfer in student.transfers:
            print(f"DEBUG: Found transfer: {transfer.course_id} | {transfer.source_institution}")
            if transfer.course_id:
                completed_course_ids.add(transfer.course_id)
        
        print(f"DEBUG: Completed IDs after transfers: {completed_course_ids}")
        
        # Calculate Credits Earned So Far
        # Note: We sum credits from completed internal courses + ALL transfer credits
        # (Even general elective transfers count towards total)
        credits_earned = sum([self.db.query(Course).get(c_id).credits for c_id in completed_course_ids if self.db.query(Course).get(c_id)])
        
        # Fix: The above line might double count if we just added transfers to completed_course_ids?
        # Actually, separate logic is safer:
        # Internal Credits
        internal_completed = {e.course_id for e in completed_enrollments}
        credits_earned = sum([self.db.query(Course).get(c_id).credits for c_id in internal_completed])
        
        # Transfer Credits (ALL transfers count towards total unit cap)
        credits_earned += sum([t.credits for t in student.transfers])

        # 4. Multi-Term Setup
        all_possible_terms = ["Spring2026", "Summer2026", "Fall2026", "Spring2027", "Summer2027", "Fall2027"]
        
        if target_term in all_possible_terms:
            start_idx = all_possible_terms.index(target_term)
            TERMS = all_possible_terms[start_idx:]
            # Limit to reasonable horizon (e.g. 4 terms max for MVP stability or let it run)
            if len(TERMS) > 5: TERMS = TERMS[:5] 
        else:
            TERMS = all_possible_terms[:4]

        if not include_summer:
            TERMS = [t for t in TERMS if "Summer" not in t]

        # 5. Fetch Universe & Rules (The "Brain" Upgrade)
        all_courses = {c.id: c for c in self.db.query(Course).all()}
        
        # Build Rule Map from ProgramCourse
        program_rules = {pc.course_id: pc for pc in program.program_courses}
        
        valid_course_ids = []
        for c_id, course in all_courses.items():
            if c_id in program_rules:
                valid_course_ids.append(c_id)
            elif course.level == program.level:
                valid_course_ids.append(c_id)

        # 6. Gurobi Model
        m = gp.Model("MultiTermScheduler")
        m.setParam('OutputFlag', 0)

        x = {} 
        for c_id in valid_course_ids:
            if c_id in completed_course_ids: continue
                
            for term in TERMS:
                x[c_id, term] = m.addVar(vtype=GRB.BINARY, name=f"x_{c_id}_{term}")

        # Constraint A: Mandatory Courses
        # If is_required=True AND not completed -> Must take exactly once
        # If is_required=False OR completed -> Must take at most once (Uniqueness)
        
        for c_id in valid_course_ids:
            if c_id in completed_course_ids: continue
            
            rule = program_rules.get(c_id)
            is_mandatory = rule.is_required if rule else False
            
            total_vars = gp.quicksum(x[c_id, t] for t in TERMS)
            
            if is_mandatory:
                m.addConstr(total_vars == 1, f"Mandatory_{c_id}")
            else:
                m.addConstr(total_vars <= 1, f"Uniqueness_{c_id}")

        # Constraint B: Max Credits per Term
        for term in TERMS:
            term_load = gp.quicksum(
                x[c_id, term] * all_courses[c_id].credits
                for c_id in valid_course_ids
                if (c_id, term) in x
            )
            limit = 6 if "Summer" in term else max_credits
            m.addConstr(term_load <= limit, f"Cap_{term}")

        # Constraint C: Total Program Credits
        # We must graduate! Total Credits >= Program Requirement
        # Sum(New Credits) + Earned >= Required
        
        # Calculate 'New Credits' variable expression
        new_credits_expr = gp.quicksum(
            x[c_id, term] * all_courses[c_id].credits
            for c_id in valid_course_ids
            for term in TERMS
            if (c_id, term) in x
        )
        
        credits_needed = max(0, program.total_credits - credits_earned)
        if credits_needed > 0:
             m.addConstr(new_credits_expr >= credits_needed, "GraduationRequirement")

        # Constraint D: Prerequisites (Strict)
        for c_id in valid_course_ids:
            if (c_id, TERMS[0]) not in x: continue 
            
            course_obj = all_courses[c_id]
            prereqs = [p.id for p in course_obj.prerequisites]
            
            for p_id in prereqs:
                if p_id in completed_course_ids: continue
                
                # If prereq impossible to take (not in valid set), block C
                if p_id not in valid_course_ids:
                     m.addConstr(gp.quicksum(x[c_id, t] for t in TERMS) == 0, f"Blocked_{c_id}_by_missing_{p_id}")
                     continue

                for t_idx, term in enumerate(TERMS):
                    # Strict: Prereq must be in earlier term
                    if t_idx == 0:
                        m.addConstr(x[c_id, term] == 0, f"PrereqFail_{c_id}_{term}")
                    else:
                        prev_terms = TERMS[:t_idx]
                        p_done_before = gp.quicksum(x[p_id, pt] for pt in prev_terms)
                        m.addConstr(x[c_id, term] <= p_done_before, f"Order_{c_id}_{p_id}_{term}")

        # Objective: Mode-Based Optimization
        if mode == "balanced":
            # Balanced Mode: Minimize variance in term loads WHILE respecting course priority
            # Calculate average load target
            avg_load = credits_needed / len(TERMS) if len(TERMS) > 0 else 0
            
            # Create deviation variables for each term
            deviation_vars = {}
            for t_idx, term in enumerate(TERMS):
                deviation_vars[term] = m.addVar(vtype=GRB.CONTINUOUS, name=f"dev_{term}")
            
            # Constrain deviations to be absolute difference from average
            for term in TERMS:
                term_load = gp.quicksum(
                    x[c_id, term] * all_courses[c_id].credits
                    for c_id in valid_course_ids
                    if (c_id, term) in x
                )
                # deviation >= load - avg and deviation >= avg - load
                m.addConstr(deviation_vars[term] >= term_load - avg_load, f"dev_pos_{term}")
                m.addConstr(deviation_vars[term] >= avg_load - term_load, f"dev_neg_{term}")
            
            # PRIMARY objective: Foundation -> Core -> Elective (with time discount)
            # SECONDARY objective: Minimize variance
            obj = 0
            
            # Strong priority for proper course sequencing
            for c_id in valid_course_ids:
                if (c_id, TERMS[0]) not in x: continue
                rule = program_rules.get(c_id)
                course_type = rule.type if rule else "elective"
                
                # Use same weights as standard mode to maintain priority
                if course_type == "foundation":
                    base_weight = 5000
                elif course_type == "core":
                    base_weight = 1000
                elif course_type == "concentration":
                    base_weight = 500
                else:
                    base_weight = 10
                
                for t_idx, term in enumerate(TERMS):
                    if (c_id, term) in x:
                        # Add time discount to encourage earlier completion of important courses
                        discount = 1.0 - (0.05 * t_idx)
                        obj += x[c_id, term] * base_weight * discount
            
            # Add variance penalty (much smaller weight so it doesn't override priority)
            # Negative because we want to minimize deviations
            obj -= gp.quicksum(deviation_vars[term] for term in TERMS) * 5
            
        elif mode == "fast":
            # Fast Track Mode: Aggressive time discount
            obj = 0
            for c_id in valid_course_ids:
                if (c_id, TERMS[0]) not in x: continue
                
                rule = program_rules.get(c_id)
                course_type = rule.type if rule else "elective"
                
                if course_type == "foundation":
                    base_weight = 5000
                elif course_type == "core":
                    base_weight = 1000
                elif course_type == "concentration":
                    base_weight = 500
                else:
                    base_weight = 10
                
                for t_idx, term in enumerate(TERMS):
                    # Aggressive time discount (0.2 per term instead of 0.05)
                    discount = 1.0 - (0.2 * t_idx)
                    if discount > 0:
                        obj += x[c_id, term] * base_weight * discount
        
        else:  # mode == "standard" or default
            # Standard Mode: Priority Weighting with moderate time discount
            obj = 0
            for c_id in valid_course_ids:
                if (c_id, TERMS[0]) not in x: continue
                
                rule = program_rules.get(c_id)
                course_type = rule.type if rule else "elective"
                
                # DB-Driven Weights
                if course_type == "foundation":
                    base_weight = 5000
                elif course_type == "core":
                    base_weight = 1000
                elif course_type == "concentration":
                    base_weight = 500
                else:
                    base_weight = 10 # Elective
                
                for t_idx, term in enumerate(TERMS):
                    # Time Discount: Encourage earlier completion
                    discount = 1.0 - (0.05 * t_idx) 
                    obj += x[c_id, term] * base_weight * discount
        
        m.setObjective(obj, GRB.MAXIMIZE)
        m.optimize()

        # 7. Extract Results
        recommended = []
        total_new_credits = 0
        status_msg = "INFEASIBLE"
        
        if m.status == GRB.OPTIMAL:
            status_msg = "OPTIMAL_PLAN"
            for term in TERMS:
                for c_id in valid_course_ids:
                    if (c_id, term) in x and x[c_id, term].X > 0.5:
                        c = all_courses[c_id]
                        recommended.append(ScheduleItem(
                            course_id=c.id,
                            term=term,
                            section=1
                        ))
                        total_new_credits += c.credits

        return OptimizationResult(
            student_id=student_id,
            recommended_courses=recommended,
            total_credits=total_new_credits + credits_earned, # Logic: Total Projected
            status=status_msg
        )
