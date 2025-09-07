namespace EventsAPI.DTOs.Events
{
    public class EventDto
    {
        public Guid Id { get; set; }
        public string Name { get; set; }
        public string? Description { get; set; }
        public DateTime DateTime { get; set; }
        public string Location { get; set; }
        public DateTime RegistrationDeadline { get; set; }
        public Guid CompanyId { get; set; }
        public string CompanyName { get; set; }
        public Guid ManagerId { get; set; }
        public string ManagerName { get; set; }
        public int RegistrationsCount { get; set; }
        public DateTime? RegistrationDate { get; set; }
    }
}