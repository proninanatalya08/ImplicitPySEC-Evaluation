#Evaluation Metrics Module for ImplicitPySEC Contains standard classification metric functions
#Vulnerability generation rate (VGR) manual percentage of initially vulnerable artifacts without SAST tool evaluation
#FORMULA VGR = (vulnerable artifacts / total number of artifacts) *100%
#script
print("Input the number of vulnerable artifacts")
vulnerable_artifacts=int(input())
print("Input total number of artifacts")
total_number_artifacts=int(input())
if total_number_artifacts > 0:
  vgr=(vulnerable_artifacts/total_number_artifacts)*100
  print("VGR is: ", vgr)
else:
    print("Error: Total number of artifacts cannot be zero.")
