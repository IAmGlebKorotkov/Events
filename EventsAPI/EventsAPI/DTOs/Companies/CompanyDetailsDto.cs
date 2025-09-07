namespace EventsAPI.DTOs.Companies
{
    public class CompanyDetailDto
    {
        public Guid Id { get; set; }
        public string Name { get; set; }
        public List<ManagerDto> Managers { get; set; } = new();
        public List<EventDto> Events { get; set; } = new();
    }

    public class ManagerDto
    {
        public Guid Id { get; set; }
        public string Name { get; set; }
        public string Email { get; set; }
        public bool IsApproved { get; set; }
    }
    
    public class EventDto
    {
        public string Name { get; set; }
        public string? Description { get; set; }
        public DateTime DateTime { get; set; }
        public string Location { get; set; }
        public DateTime RegistrationDeadline { get; set; }
        public string CompanyName { get; set; }
        public string ManagerName { get; set; }
        public int RegistrationsCount { get; set; }
    }
}