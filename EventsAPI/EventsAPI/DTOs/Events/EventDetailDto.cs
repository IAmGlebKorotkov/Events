namespace EventsAPI.DTOs.Events
{
    public class EventDetailDto
    {
        public Guid Id { get; set; }
        public string Name { get; set; }
        public string Description { get; set; }
        public DateTime DateTime { get; set; }
        public string Location { get; set; }
        public DateTime RegistrationDeadline { get; set; }
        
        public Guid CompanyId { get; set; }
        public string CompanyName { get; set; }
        
        public Guid ManagerId { get; set; }
        public string ManagerName { get; set; }
        public string ManagerEmail { get; set; }
        
        public int RegistrationsCount { get; set; }
        public int AvailableSlots { get; set; }
        
        public List<EventParticipantDto> Participants { get; set; } = new();
    }

    public class EventParticipantDto
    {
        public Guid StudentId { get; set; }
        public string StudentName { get; set; }
        public string StudentEmail { get; set; }
        public DateTime RegistrationDate { get; set; }
        public bool IsApproved { get; set; }
    }
}